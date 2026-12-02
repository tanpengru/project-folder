"""PAI v7 budget ingestion and published FI register. Amounts in SGD million."""
import io, re, json, uuid, sqlite3, difflib, math
from datetime import datetime
import pandas as pd
import openpyxl

METRICS=['approved','commitment','cashflow']
ALIASES={'mtc':'MTC','hhp':'HHP','uss':'USS','uss up till end cy2026':'USS','snde':'SNDE','ar':'AR / NRI','ar and nri':'AR / NRI','acad research':'AR / NRI','i e':'I&E','ie':'I&E','mpwr':'Talent','riet':'Talent','manpower':'Talent','talent':'Talent'}
def norm(x): return re.sub(r'[^a-z0-9]+',' ',str(x or '').lower()).strip()
def text(x): return '' if x is None else str(x).strip().replace('\u200b','')

def is_reserve(value):
    """Identify central, unallocated reserve labels, not DH WS top-ups."""
    if value is None or pd.isna(value):
        return False
    return norm(value) in {
        'ws', 'white space', 'whitespace', 'reserve', 'central reserve',
        'central ws', 'central white space', 'central whitespace',
        'central white space reserve', 'central ws reserve',
        'unallocated white space', 'unallocated ws', 'remaining white space',
        'ws reserve', 'white space reserve', 'central ws remaining',
        'central white space remaining', 'white space remaining',
        'remaining central white space', 'remaining ws',
    }

def amount(x,factor):
    if x is None or text(x).lower() in ('','-','—','n/a','na'): return None
    try:
        v=float(str(x).replace(',','').replace('$',''))*factor
        return v if math.isfinite(v) else None
    except (ValueError,TypeError): return None

def unreported(x):
    return x is None or text(x).lower() in ('', '-', '—', '–', 'n/a', 'na')

def fund(x): return 'NR Fund' if re.search(r'\bnr\s+fund(?:ed|ing)?\b',norm(x)) else 'Min Voted'
def excluded(name):
    n=norm(name); return ('fy23' in n and 'jun 2024' in n) or ('fy25' in n and ('oct2026' in n or 'oct 2026' in n))
def extract(blob,meta,domains,factor=1e-6):
    if excluded(meta['filename']): raise ValueError('Superseded workbook excluded')
    w=openpyxl.load_workbook(io.BytesIO(blob),data_only=True,read_only=True)
    out=[]; notes=[]
    try:
        for s in w:
            dh=ALIASES.get(norm(s.title)); standard=s.title.startswith('FI_') and s.title!='FI_Template'
            if standard: dh=s.title[3:]
            if not dh: continue
            d=next((d for d in domains if dh in (d['dh_id'],d['dh_name'],d['comparable'])),None)
            if not d: notes.append('Unmapped sheet '+s.title); continue
            rows=list(s.values); header=None
            for i,r in enumerate(rows[:15]):
                h=[norm(v) for v in r]
                if any(v in ('name of fi','funding initiative fi','fi name') for v in h): header=i; break
            if header is None: notes.append('Missing FI headers: '+s.title); continue
            h=[norm(v) for v in rows[header]]
            def col(pred): return next((i for i,v in enumerate(h) if pred(v)),None)
            cols={'name':col(lambda v:v in ('name of fi','funding initiative fi','fi name')),'fund_raw':col(lambda v:'fund source' in v or 'funding source' in v),'agency':col(lambda v:v=='ia' or 'implementing agency' in v),'approval_date':col(lambda v:v in ('date of approval','approval date')),'commitment_end':col(lambda v:'commitment end' in v),'cashflow_end':col(lambda v:'cashflow end' in v),'original':col(lambda v:'allocation at fi approval' in v or v=='original allocation'),'approved':col(lambda v:('allocation at' in v and 'end' in v) or 'allocation at 1 apr' in v or v in ('approved fi funding','approved funding','approved allocation','fi approval','revised allocation')),'commitment':col(lambda v:'commitment at' in v or v in ('revised commitment','commitment')),'cashflow':col(lambda v:'cashflow at' in v or v in ('cumulative cashflow','cashflow')),'remarks':col(lambda v:'remark' in v or 'comment' in v),'status':col(lambda v:'fi status' in v),'ws':col(lambda v:'white space funding' in v),'planned':col(lambda v:'planned allocation' in v)}
            if cols['approved'] is None: cols['approved']=cols['original']
            if cols['approved'] is None: notes.append('No allocation column: '+s.title)
            active=meta['year']!=1 or meta['tranche']!='RIE2025' or 'FY21 Summary' not in w.sheetnames
            for i,r in enumerate(rows[header+1:],header+2):
                serial=text(r[0]); marker=norm(serial)
                if re.fullmatch(r'rie\s*20\d\d',marker): active=marker.replace(' ','')==meta['tranche'].lower(); continue
                if not active: continue
                def get(k): j=cols[k]; return r[j] if j is not None and j<len(r) else None
                name=text(get('name'))
                if not name or not (standard or re.fullmatch(r'\d+(?:\.\d+)?[a-z]?',serial,re.I)): continue
                if re.search(r'\b(total|subtotal)\b',norm(name)) and norm(name).startswith(('total','subtotal')): continue
                raw=text(get('fund_raw')); remarks=text(get('remarks')); vals={k:amount(get(k),factor if standard else 1e-6) for k in METRICS+['original','ws','planned']}
                raw_metrics = {k: get(k) for k in METRICS}
                for k in ('commitment', 'cashflow'):
                    if cols[k] is not None and unreported(raw_metrics[k]): vals[k] = 0.0
                if vals['approved'] is None and vals['planned'] is not None and 'not an fi' not in remarks.lower():
                    vals['approved']=vals['planned']
                    remarks=(remarks+' | Planned allocation used as budget proxy').strip(' |')
                omit='not an fi' in remarks.lower()
                out.append(dict(row_id=f'{s.title}:{i}',dh_id=d['dh_id'],name=name,fund_raw=raw,funding=fund(raw),agency=text(get('agency')),approval_date=text(get('approval_date')),commitment_end=text(get('commitment_end')),cashflow_end=text(get('cashflow_end')),remarks=remarks,status=text(get('status')),sheet=s.title,row=i,include=not omit,raw_metrics={k:text(v) for k,v in raw_metrics.items()},missing_metric_columns=[k for k in METRICS if cols[k] is None],**vals))
        return out,notes
    finally:w.close()

def init(connect):
    with connect() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS fi_master_v7(id TEXT PRIMARY KEY,tranche TEXT NOT NULL,name TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS fi_alias_v7(tranche TEXT,dh TEXT,alias TEXT,master_id TEXT REFERENCES fi_master_v7(id),PRIMARY KEY(tranche,dh,alias,master_id));
        CREATE TABLE IF NOT EXISTS fi_detail_v7(snapshot_id TEXT REFERENCES snapshots(id) ON DELETE CASCADE,row_id TEXT,master_id TEXT REFERENCES fi_master_v7(id),dh_id TEXT,name TEXT,funding TEXT,agency TEXT,approved REAL,commitment REAL,cashflow REAL,payload TEXT,PRIMARY KEY(snapshot_id,row_id));
        CREATE TABLE IF NOT EXISTS fund_map_v7(raw TEXT PRIMARY KEY,category TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS ws_v7(snapshot_id TEXT REFERENCES snapshots(id) ON DELETE CASCADE,dh TEXT,amount REAL,PRIMARY KEY(snapshot_id,dh));
        CREATE TABLE IF NOT EXISTS ws_meta_v7(snapshot_id TEXT PRIMARY KEY REFERENCES snapshots(id) ON DELETE CASCADE,pool REAL,source TEXT);
        CREATE TABLE IF NOT EXISTS review_v7(id TEXT PRIMARY KEY,stage TEXT,payload TEXT,reviewed_at TEXT);
        CREATE TABLE IF NOT EXISTS published_v7(snapshot_id TEXT PRIMARY KEY REFERENCES snapshots(id) ON DELETE CASCADE);
        CREATE INDEX IF NOT EXISTS fi_detail_master_idx ON fi_detail_v7(master_id,snapshot_id);''')

def propose(connect,meta,rows):
    with connect() as c:
        aliases=c.execute('SELECT a.dh,a.alias,a.master_id,m.name FROM fi_alias_v7 a JOIN fi_master_v7 m ON m.id=a.master_id WHERE a.tranche=?',(meta['tranche'],)).fetchall(); maps=dict(c.execute('SELECT raw,category FROM fund_map_v7'))
        history=c.execute('SELECT d.master_id,d.funding,d.agency,d.approved,d.commitment,d.cashflow,s.year,s.half FROM fi_detail_v7 d JOIN snapshots s ON s.id=d.snapshot_id WHERE s.tranche=? AND (s.year<? OR (s.year=? AND s.half<?)) ORDER BY s.year,s.half',(meta['tranche'],meta['year'],meta['year'],meta['half'])).fetchall()
    prior={r[0]:r[1:] for r in history}
    for r in rows:
        a=norm(r['name']); matches=[x for x in aliases if x[0]==r['dh_id']]; exact={x[2] for x in matches if x[1]==a}; best=sorted(matches,key=lambda x:difflib.SequenceMatcher(None,a,x[1]).ratio(),reverse=True)
        r['master_id']=next(iter(exact)) if len(exact)==1 else 'NEW'; r['suggestion']=best[0][2] if best and difflib.SequenceMatcher(None,a,best[0][1]).ratio()>=.65 else ''
        r['funding']=maps.get(norm(r['fund_raw']),r['funding']); issues=[]
        if r['master_id']=='NEW': issues.append('Similar FI' if r['suggestion'] else 'New FI')
        if not r['fund_raw'] or (norm(r['fund_raw']) not in maps and norm(r['fund_raw']) not in ('nr fund','nr funded','min voted','mti voted','mti a star')): issues.append('Verify funding source')
        if not r['agency']: issues.append('Missing agency')
        if r['approved'] is None: issues.append('Missing FI allocation')
        for k in ('commitment','cashflow'):
            if r[k] is None: issues.append('Unresolved '+k)
        if r['approved'] is not None and r['commitment'] is not None and r['commitment']>r['approved']: issues.append('Commitment exceeds allocation')
        if r['master_id'] in prior:
            p=prior[r['master_id']]
            if p[0]!=r['funding'] or p[1]!=r['agency']: issues.append('Funding/agency changed')
            for k,v in zip(METRICS,p[2:5]):
                if v is not None and r[k] is not None and (abs(v-r[k])>.000001 if k=='approved' else r[k]<v-.000001): issues.append(k+' changed/reduced')
        if r['commitment'] is not None and r['cashflow'] is not None and r['cashflow']>r['commitment']: issues.append('Cashflow exceeds commitment')
        if 'Planned allocation used as budget proxy' in r['remarks']: issues.append('Verify planned allocation proxy')
        if not r['include']: issues.append('Excluded row')
        r['issues']='; '.join(issues); r['verified']=not issues; r['review_note']=''
    return rows

def reconcile(domains,rows):
    result=[]
    for d in domains:
        rr=[r for r in rows if r['include'] and r['dh_id']==d['dh_id']]
        for k in METRICS:
            vals=[r[k] for r in rr if r[k] is not None and pd.notna(r[k])]; total=sum(vals) if vals else None; summary=d.get(k); complete=bool(rr) and len(vals)==len(rr)
            variance=total-summary if complete and summary is not None and total is not None else None
            result.append(dict(DH=d['dh_id'],Metric=k,Summary=summary,Detail=total,Coverage=f'{len(vals)}/{len(rr)}',Variance=variance,Status='Matched' if variance is not None and abs(variance)<=.01 else 'Review'))
    return result

def publish(connect,meta,blob,domains,rows,ws,reason,replace):
    sid=uuid.uuid4().hex
    with connect() as c:
        c.execute('BEGIN IMMEDIATE')
        old=c.execute('SELECT id FROM snapshots WHERE tranche=? AND year=? AND half=?',(meta['tranche'],meta['year'],meta['half'])).fetchone()
        if old and not replace: raise ValueError('Confirm replacement')
        if old: c.execute('DELETE FROM snapshots WHERE id=?',old)
        c.execute('INSERT INTO snapshots VALUES (?,?,?,?,?,?,?,?,?)',(sid,*[meta[k] for k in ('tranche','year','half','report_date','filename')],blob,meta['envelope'],meta['ws']))
        rec=reconcile(domains,rows)
        for d in domains:
            partial=set(filter(None,d.get('partial','').split(',')))
            for x in rec:
                if rows and x['DH']==d['dh_id'] and x['Status']!='Matched': partial.add(x['Metric'])
            c.execute('INSERT INTO domains VALUES (?,?,?,?,?,?,?,?,?,?)',(sid,*[d[k] for k in ('dh_id','dh_name','comparable','initial','allocation','approved','commitment','cashflow')],','.join(sorted(partial))))
        for r in rows:
            if not r['include']: continue
            mid=r['master_id']
            if mid=='NEW':
                mid=meta['tranche']+'-FI-'+uuid.uuid4().hex[:12]; c.execute('INSERT INTO fi_master_v7 VALUES (?,?,?)',(mid,meta['tranche'],r['name']))
            elif not c.execute('SELECT 1 FROM fi_master_v7 WHERE id=? AND tranche=?',(mid,meta['tranche'])).fetchone(): raise ValueError('Invalid FI identity')
            c.execute('INSERT OR IGNORE INTO fi_alias_v7 VALUES (?,?,?,?)',(meta['tranche'],r['dh_id'],norm(r['name']),mid))
            payload=json.dumps(r,default=str,ensure_ascii=False)
            c.execute('INSERT INTO fi_detail_v7 VALUES (?,?,?,?,?,?,?,?,?,?,?)',(sid,r['row_id'],mid,r['dh_id'],r['name'],r['funding'],r['agency'],*[r[k] for k in METRICS],payload))
            c.execute('INSERT INTO initiatives VALUES (?,?,?,?,?,?,?,?)',(sid,r['dh_id'],r['row_id'],r['name'],*[r[k] for k in METRICS],payload))
            if r['fund_raw'] and r.get('remember_mapping'): c.execute('INSERT OR REPLACE INTO fund_map_v7 VALUES (?,?)',(norm(r['fund_raw']),r['funding']))
        amounts,pool,source=ws
        c.executemany('INSERT INTO ws_v7 VALUES (?,?,?)',[(sid,k,v) for k,v in amounts.items()]); c.execute('INSERT INTO ws_meta_v7 VALUES (?,?,?)',(sid,pool,source))
        c.execute('INSERT INTO published_v7 VALUES (?)',(sid,))
        c.execute('INSERT INTO review_v7 VALUES (?,?,?,?)',(uuid.uuid4().hex,f"{meta['tranche']} Y{meta['year']}{meta['half']}",json.dumps(dict(meta=meta,rows=rows,reconciliation=rec,reason=reason,previous_snapshot=old),default=str),datetime.now().isoformat()))
    return sid

def detail(connect):
    with connect() as c:
        return pd.read_sql_query('SELECT d.*,m.name AS canonical_name,s.tranche,s.year,s.half,s.report_date,s.filename FROM fi_detail_v7 d JOIN fi_master_v7 m ON m.id=d.master_id JOIN snapshots s ON s.id=d.snapshot_id JOIN published_v7 p ON p.snapshot_id=s.id',c)

def numeric_metrics(df):
    """Normalise reporting amounts without changing stored records or units."""
    df = df.copy()
    for metric in METRICS:
        if metric not in df:
            df[metric] = float('nan')
        values = df[metric].astype(str).str.strip().str.replace(',', '', regex=False).str.replace('$', '', regex=False)
        values = values.str.replace(r'^\((.*)\)$', r'-\1', regex=True)
        df[metric] = pd.to_numeric(values, errors='coerce').astype('float64').replace([float('inf'), -float('inf')], float('nan'))
    return df


def quality_records(df):
    """Current exceptions across all published snapshots, not just latest period."""
    df = numeric_metrics(df)
    issues = []
    for r in df.itertuples():
        flags = []
        if pd.isna(r.approved): flags.append('Missing FI allocation')
        for k in ('commitment', 'cashflow'):
            if pd.isna(getattr(r,k)): flags.append('Unresolved '+k)
        if pd.notna(r.approved) and pd.notna(r.commitment) and r.commitment > r.approved: flags.append('Commitment exceeds allocation')
        if pd.notna(r.cashflow) and pd.notna(r.commitment) and r.cashflow > r.commitment: flags.append('Cashflow exceeds commitment')
        issues.append('; '.join(flags))
    df['quality_issue'] = issues
    return df[df.quality_issue != ''].copy()


def quality_review(df, key):
    import streamlit as st
    st.subheader('Data Quality Review')
    st.caption('All published reporting periods. Legacy unresolved values are retained until their source is verified.')
    q = quality_records(df)
    st.metric('Records with missing FI allocation', int(q.approved.isna().sum()))
    mode = st.selectbox('Issue', ['Missing FI allocation', 'All budget exceptions'], key=key+'dqissue')
    if mode == 'Missing FI allocation': q = q[q.approved.isna()]
    for col, label in [('tranche','Tranche'), ('dh_id','DH'), ('year','Reporting year'), ('half','Reporting half')]:
        options = sorted(q[col].dropna().unique().tolist())
        selected = st.multiselect(label, options, key=key+'dq'+col)
        if selected: q = q[q[col].isin(selected)]
    columns = ['tranche','year','half','dh_id','master_id','canonical_name','funding','agency',*METRICS,'filename','row_id','quality_issue']
    show = q.sort_values(['tranche','dh_id','canonical_name','year','half'])[columns].rename(columns={'approved':'FI allocation','filename':'Source workbook','row_id':'Source sheet and row'})
    st.write(f'{len(show)} affected reporting records')
    st.dataframe(show, hide_index=True, use_container_width=True)
    st.download_button('Export data quality records', show.to_csv(index=False), 'fi_data_quality.csv', key=key+'dqexport')
    if show.empty: st.info('No matching exceptions.')


def explorer(connect,key='explorer',register=False):
    import streamlit as st
    import plotly.express as px
    df=numeric_metrics(detail(connect))
    st.subheader('FI Master Database' if register else 'Budget Explorer')
    if df.empty: st.info('Publish a verified budget submission to populate the FI register.'); return
    if register:
        view = st.radio('Database view', ['FI Register', 'Data Quality Review'], horizontal=True, key=key+'view')
        if view == 'Data Quality Review':
            quality_review(df, key)
            return
    tr=st.selectbox('Tranche',sorted(df.tranche.unique()),key=key+'tr'); t=df[df.tranche==tr]; periods=t[['snapshot_id','year','half','report_date']].drop_duplicates().sort_values(['year','half','report_date']); opts={r.snapshot_id:f'Y{r.year}{r.half} · {r.report_date}' for r in periods.itertuples()}; sid=st.selectbox('Reporting snapshot',list(opts),index=len(opts)-1,format_func=opts.get,key=key+'period'); d=t[t.snapshot_id==sid].copy()
    a,b,c=st.columns(3)
    for widget,col,label in [(a,'dh_id','DH'),(b,'funding','Funding source'),(c,'agency','Implementing agency')]:
        vals=sorted(d[col].fillna('').unique()); chosen=widget.multiselect(label,vals,key=key+col); d=d[d[col].isin(chosen)] if chosen else d
    q=st.text_input('Search FI name or ID',key=key+'q'); d=d[d.canonical_name.str.contains(q,case=False,regex=False)|d.master_id.str.contains(q,case=False,regex=False)]
    st.caption('FI-level records only. Summary-only funding and central reserves are not included. Missing amounts remain missing; * denotes partial totals.')
    cols=st.columns(4); cols[0].metric('Unique FIs',d.master_id.nunique())
    for w,k in zip(cols[1:],METRICS):
        v=d[k].sum(min_count=1); w.metric({'approved':'FI allocation','commitment':'Commitment','cashflow':'Cashflow'}[k], 'N/A' if pd.isna(v) else f'S${v:,.2f}M'+(' *' if d[k].isna().any() else ''))
    if d.empty: st.info('No matching records'); return
    if not register:
        a,b,c=st.columns(3); group=a.selectbox('Group by',['DH','Funding source','Agency','FI'],key=key+'group'); metric=b.selectbox('Indicator',METRICS,format_func=lambda x:'Allocation' if x=='approved' else x.title(),key=key+'metric'); basis=c.radio('Display',['Amount','Share of total','% of FI allocation'],key=key+'basis'); g={'DH':'dh_id','Funding source':'funding','Agency':'agency','FI':'master_id'}[group]; agg=d.groupby(g,dropna=False)[METRICS].sum(min_count=1).reset_index(); agg['value']=agg[metric]; agg['label']=agg[g].map(dict(zip(d.master_id,d.canonical_name))) if g=='master_id' else agg[g]; total=d[metric].sum(min_count=1)
        if basis=='Share of total': agg['value']=agg.value/total*100 if pd.notna(total) and total>0 and not d[metric].isna().any() else float('nan')
        elif basis=='% of FI allocation': agg['value']=agg.value/agg.approved.where(agg.approved>0)*100; bad=d.groupby(g)[[metric,'approved']].apply(lambda x:x.isna().any().any()); agg.loc[agg[g].isin(bad[bad].index),'value']=float('nan')
        agg=agg.sort_values('value'); fig=px.bar(agg,x='value',y='label',orientation='h',custom_data=[g],labels={'value':'S$M' if basis=='Amount' else '%','label':group},height=max(320,min(900,35*len(agg)+100))); event=st.plotly_chart(fig,use_container_width=True,on_select='rerun',selection_mode='points',key=key+'chart'+group+metric+basis)
        points=event.selection.points
        if points:
            pick=points[0].get('customdata',[None])[0]; st.caption('Selected: '+str(pick)); d=d[d[g]==pick] if pick is not None else d
    show=d[['master_id','canonical_name','dh_id','funding','agency',*METRICS]].rename(columns={'approved':'allocation'}); st.dataframe(show,hide_index=True,use_container_width=True); st.download_button('Export filtered FI records',show.to_csv(index=False),'fi_records.csv',key=key+'export')
    if d.empty:return
    names = dict(zip(d.master_id, d.canonical_name))
    mid = st.selectbox('Inspect FI profile', list(names),
                       format_func=lambda x: str(names[x]) + ' · ' + str(x),
                       key=key+'profile')
    h = t[t.master_id == mid].sort_values(['year', 'half']).copy()
    hist = h.groupby(['year', 'half'])[METRICS].sum(min_count=1).reset_index()
    hist['Period'] = 'Y' + hist.year.astype(str) + hist.half.fillna('').astype(str)
    hist_long = hist.melt(id_vars=['Period'], value_vars=METRICS,
                          var_name='Budget Metric', value_name='Amount')
    hist_long['Budget Metric'] = hist_long['Budget Metric'].map(
        {'approved': 'FI allocation', 'commitment': 'Commitment', 'cashflow': 'Cashflow'})
    if hist_long['Amount'].notna().any():
        fig = px.line(hist_long, x='Period', y='Amount', color='Budget Metric',
                      markers=True, labels={'Amount': 'S$M'},
                      category_orders={'Period': hist['Period'].tolist()})
        fig.update_traces(connectgaps=False)
        fig.update_layout(hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True, key=key+'history')
    else:
        st.info('No historical budget amounts available for this FI.')
    if h[METRICS].isna().any().any():
        st.caption('Historical totals may be partial where source amounts are missing or invalid.')
    st.dataframe(h[['year','half','dh_id','funding','agency',*METRICS]], hide_index=True)
    with st.expander('Source records and review details'):
        for r in h.itertuples(): st.write(r.filename); st.json(json.loads(r.payload))
