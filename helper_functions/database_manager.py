"""Budget database round-trip and historical DH analysis."""
import io, sqlite3, tempfile, hashlib, json, uuid, math
from pathlib import Path
from datetime import datetime
from contextlib import closing
import pandas as pd
import streamlit as st
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill

EDIT = {'snapshots': {'envelope','ws','report_date'}, 'domains': {'dh_name','comparable','initial','allocation','approved','commitment','cashflow'}, 'fi_master_v7': {'name'}, 'fi_detail_v7': {'name','funding','agency','approved','commitment','cashflow'}, 'fund_map_v7': {'category'}, 'ws_v7': {'amount'}, 'ws_meta_v7': {'pool','source'}}
NUM = {'envelope','ws','initial','allocation','approved','commitment','cashflow','amount','pool'}
def q(s): return '"'+s.replace('"','""')+'"'
def tables(c): return [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
def cols(c,t): return c.execute('PRAGMA table_info('+q(t)+')').fetchall()
def fingerprint(c):
    h=hashlib.sha256()
    for line in c.iterdump(): h.update(line.encode()); h.update(b'\n')
    return h.hexdigest()
def backup(c):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'backup.db'
        with closing(sqlite3.connect(p)) as dst: c.backup(dst)
        return p.read_bytes()
def export_excel(c):
    w=Workbook(); info=w.active; info.title='README'; info.append(['Database fingerprint',fingerprint(c)]); info.append(['Instructions','Edit blue headers only. Amounts in SGD million. Blank means unknown. IDs, audit records and original workbook blobs are preserved in SQLite. Existing rows only; use submissions for new periods/FIs.'])
    for t in tables(c):
        if len(t)>31: raise ValueError('Table name exceeds Excel limit: '+t)
        fields=[r[1] for r in cols(c,t) if r[2].upper()!='BLOB' and r[1] not in ('payload','metadata')]; sh=w.create_sheet(t); sh.append(fields)
        for cell in sh[1]: cell.font=Font(bold=True,color='FFFFFF'); cell.fill=PatternFill('solid',fgColor='2563EB' if cell.value in EDIT.get(t,set()) else '64748B')
        for row in c.execute('SELECT '+','.join(map(q,fields))+' FROM '+q(t)):
            sh.append(list(row))
            for cell in sh[sh.max_row]:
                if isinstance(cell.value,str): cell.data_type='s'
        sh.freeze_panes='A2'; sh.auto_filter.ref=sh.dimensions
    out=io.BytesIO(); w.save(out); return out.getvalue()
def changes(c,blob):
    w=load_workbook(io.BytesIO(blob),read_only=True,data_only=False)
    try:
        if w['README']['B1'].value!=fingerprint(c): raise ValueError('Database changed since export. Download a fresh copy.')
        out=[]
        for t,editable in EDIT.items():
            if t not in tables(c): continue
            if t not in w.sheetnames: raise ValueError('Missing sheet '+t)
            fields=[r[1] for r in cols(c,t) if r[2].upper()!='BLOB' and r[1] not in ('payload','metadata')]; pk=[r[1] for r in sorted(cols(c,t),key=lambda r:r[5]) if r[5]]
            if not pk: continue
            rows=w[t].iter_rows(values_only=True); header=list(next(rows));
            if header!=fields: raise ValueError('Changed headers: '+t)
            current={tuple(r[fields.index(k)] for k in pk):dict(zip(fields,r)) for r in c.execute('SELECT '+','.join(map(q,fields))+' FROM '+q(t))}; seen=set()
            for row in rows:
                if all(v is None for v in row): continue
                new=dict(zip(fields,row)); key=tuple(new[k] for k in pk)
                if key in seen or key not in current: raise ValueError('Unknown or duplicate identifier in '+t+': '+str(key))
                seen.add(key); old=current[key]
                for k in fields:
                    v=new[k]; prev=old[k]
                    if v==prev or (v is None and prev==''): continue
                    if k not in editable: raise ValueError('Protected field changed: '+t+'.'+k)
                    if k in NUM and v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<0): raise ValueError('Invalid amount: '+t+'.'+k)
                    if k not in NUM and (not isinstance(v,str) or not v.strip() or v.startswith('=')): raise ValueError('Invalid text: '+t+'.'+k)
                    if k in ('funding','category') and v not in ('NR Fund','Min Voted'): raise ValueError('Invalid funding classification')
                    out.append((t,pk,key,k,prev,v))
            if seen!=set(current): raise ValueError('Rows removed from '+t+'; deletions not supported in Excel import.')
        return out
    finally: w.close()
def apply(c, edits, reason):
    affected=set()
    for t,pk,key,k,old,new in edits:
        c.execute('UPDATE '+q(t)+' SET '+q(k)+'=? WHERE '+' AND '.join(q(x)+'=?' for x in pk),(new,*key))
        if t=='fi_detail_v7':
            sid,rowid=key; r=c.execute('SELECT dh_id,name,funding,agency,approved,commitment,cashflow,payload FROM fi_detail_v7 WHERE snapshot_id=? AND row_id=?',key).fetchone(); dh,name,fund,agency,a,b,d,payload=r
            data=json.loads(payload or '{}'); data.update(name=name,funding=fund,agency=agency,approved=a,commitment=b,cashflow=d); payload=json.dumps(data,ensure_ascii=False)
            c.execute('UPDATE fi_detail_v7 SET payload=? WHERE snapshot_id=? AND row_id=?',(payload,*key)); c.execute('UPDATE initiatives SET fi_name=?,approved=?,commitment=?,cashflow=?,metadata=? WHERE snapshot_id=? AND dh_id=? AND fi_id=?',(name,a,b,d,payload,sid,dh,rowid)); affected.add((sid,dh))
        if t=='domains': affected.add(tuple(key))
    for sid,dh in affected:
        rows=c.execute('SELECT approved,commitment,cashflow FROM fi_detail_v7 WHERE snapshot_id=? AND dh_id=?',(sid,dh)).fetchall(); summary=c.execute('SELECT approved,commitment,cashflow,partial FROM domains WHERE snapshot_id=? AND dh_id=?',(sid,dh)).fetchone()
        if not summary: raise ValueError('Missing DH for FI')
        flags=set(filter(None,(summary[3] or '').split(',')))
        if rows:
            for i,k in enumerate(('approved','commitment','cashflow')):
                if summary[i] is None or any(r[i] is None for r in rows) or abs(sum(r[i] for r in rows)-summary[i])>.01: flags.add(k)
                else: flags.discard(k)
        c.execute('UPDATE domains SET partial=? WHERE snapshot_id=? AND dh_id=?',(','.join(sorted(flags)),sid,dh))
    c.execute('INSERT INTO review_v7 VALUES (?,?,?,?)',(uuid.uuid4().hex,'Bulk database edit',json.dumps({'reason':reason,'changes':edits},default=str),datetime.now().isoformat()))
    if c.execute('PRAGMA foreign_key_check').fetchone(): raise ValueError('Database relationship validation failed')
def save_version(c,db):
    folder=Path(db).parent/'pai_backups'; folder.mkdir(exist_ok=True); p=folder/(datetime.now().strftime('%Y%m%d_%H%M%S_')+uuid.uuid4().hex[:8]+'.db'); p.write_bytes(backup(c)); return p

def ui(connect,db,clear):
    st.subheader('Database Management'); st.caption('Exports contain sensitive internal records. Store securely. Excel edits existing records; SQLite preserves the entire database including source workbooks.')
    if st.button('Prepare database downloads',key='db_prepare'):
        with connect() as c: st.session_state['db_exports']=(export_excel(c),backup(c))
    if 'db_exports' in st.session_state:
        x,b=st.session_state['db_exports']; st.download_button('Download editable database',x,'PAI_Budget_Master.xlsx'); st.download_button('Download full SQLite database',b,'PAI_Budget.db')
    f=st.file_uploader('Upload edited database or backup',type=['xlsx','db','sqlite'],key='db_upload'); reason=st.text_area('Reason for database update',key='db_reason')
    if f:
        try:
            blob=f.getvalue()
            if f.name.lower().endswith('.xlsx'):
                with connect() as c: edits=changes(c,blob)
                st.metric('Changed fields',len(edits)); st.dataframe(pd.DataFrame([{'Table':t,'Record':str(key),'Field':k,'Before':a,'After':b} for t,pk,key,k,a,b in edits]),hide_index=True)
                st.warning('FI edits are reconciled against reported DH totals; mismatches remain flagged. Review amounts and funding classifications before publishing.')
                ok=st.checkbox('Verify all listed edits',key='db_verify')
                if st.button('Publish edited database',disabled=not(ok and reason.strip() and edits),key='db_publish'):
                    with connect() as c:
                        save_version(c,db); c.execute('BEGIN IMMEDIATE'); fresh=changes(c,blob); apply(c,fresh,reason)
                    st.session_state.pop('db_exports',None); st.session_state.pop('v7_draft',None); clear(); st.success('Database updated.'); st.rerun()
            else:
                st.warning('Full restore replaces all SQLite records. Only restore a trusted PAI backup while other users are not editing.')
                with tempfile.TemporaryDirectory() as d:
                    p=Path(d)/'candidate.db'; p.write_bytes(blob)
                    with closing(sqlite3.connect(p)) as src, connect() as dst:
                        src.execute('PRAGMA trusted_schema=OFF'); src.execute('PRAGMA query_only=ON')
                        schema=lambda c: c.execute("SELECT type,name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name").fetchall()
                        if schema(src)!=schema(dst) or src.execute('PRAGMA integrity_check').fetchone()!=('ok',) or src.execute('PRAGMA foreign_key_check').fetchone(): raise ValueError('Backup schema or integrity check failed')
                        st.dataframe(pd.DataFrame([{'Table':t,'Current':dst.execute('SELECT count(*) FROM '+q(t)).fetchone()[0],'Uploaded':src.execute('SELECT count(*) FROM '+q(t)).fetchone()[0]} for t in tables(dst)]),hide_index=True)
                        ok=st.checkbox('Confirm full replacement from trusted backup',key='db_restore_confirm')
                        if st.button('Restore entire database',disabled=not(ok and reason.strip()),key='db_restore'):
                            save_version(dst,db); src.backup(dst); dst.execute('INSERT INTO review_v7 VALUES (?,?,?,?)',(uuid.uuid4().hex,'Database restore',json.dumps({'reason':reason}),datetime.now().isoformat())); dst.commit(); st.session_state.pop('db_exports',None); st.session_state.pop('v7_draft',None); clear(); st.rerun()
        except Exception as e: st.error(str(e))
    folder=Path(db).parent/'pai_backups'; versions=sorted(folder.glob('*.db'),reverse=True) if folder.exists() else []
    if versions:
        v=st.selectbox('Previous backup versions',versions,format_func=lambda p:p.name); st.download_button('Download selected backup',v.read_bytes(),v.name)

def dh_benchmark(df,snap,lookup,sid,scale,complete,partial_metric):
    import plotly.express as px
    st.subheader('Historical DH Benchmark'); current=snap[snap.id==sid].iloc[0]; mode=st.radio('Comparison basis',['Same stage across RIE tranches','Year-on-year','Previous reporting period','Custom reporting periods'],horizontal=True,key='dhb_mode')
    now=st.selectbox('Current reporting period',list(lookup),index=list(lookup).index(sid),format_func=lookup.get,key='dhb_now'); current=snap[snap.id==now].iloc[0]; earlier=(snap.year<current.year)|((snap.year==current.year)&(snap.half<current.half))
    if mode=='Same stage across RIE tranches': candidates=snap[(snap.tranche<current.tranche)&(snap.year==current.year)&(snap.half==current.half)]
    elif mode=='Year-on-year': candidates=snap[(snap.tranche==current.tranche)&(snap.year==current.year-1)&(snap.half==current.half)]
    elif mode=='Previous reporting period': candidates=snap[(snap.tranche==current.tranche)&earlier].tail(1)
    else: candidates=snap[snap.id!=now]
    if candidates.empty: st.info('No matching historical snapshot. Choose another comparison basis.'); return
    base=st.selectbox('Benchmark period',candidates.id.tolist(),index=len(candidates)-1,format_func=lookup.get,key='dhb_base'); a=df[df.snapshot_id==base]; b=df[df.snapshot_id==now]; groups=sorted(set(a.comparable.dropna())|set(b.comparable.dropna())); metrics={'allocation':'DH allocation','approved':'FI allocation','commitment':'Commitment','cashflow':'Cashflow'}
    def val(p,k): return None if p.empty or partial_metric(p,k) else float(p[k].sum(min_count=1))
    def rate(p,k): x,y=val(p,k),val(p,'allocation'); return 100*x/y if x is not None and y else None
    def diff(x,y): return y-x if x is not None and y is not None else None
    indicator=st.selectbox('Scorecard indicator',list(metrics)[1:],format_func=metrics.get,key='dhb_metric'); rows=[]
    for g in groups:
        x,y=a[a.comparable==g],b[b.comparable==g]; r1,r2=rate(x,indicator),rate(y,indicator); rows.append({'DH':g,'Historical %':r1,'Current %':r2,'Variance (pp)':diff(r1,r2),'Quality':'Unmatched' if x.empty or y.empty else 'Partial / unavailable' if r1 is None or r2 is None else 'Reported'})
    score=pd.DataFrame(rows); st.dataframe(score,hide_index=True); st.download_button('Export DH scorecard',score.to_csv(index=False),'dh_benchmark.csv'); g=st.selectbox('Drill down to DH',groups,key='dhb_group'); x,y=a[a.comparable==g],b[b.comparable==g]; rows=[]
    for k,label in metrics.items():
        v,w=val(x,k),val(y,k); rows.append({'Indicator':label,'Historical':None if v is None else v/scale,'Current':None if w is None else w/scale,'Variance':None if diff(v,w) is None else diff(v,w)/scale,'Change %':100*(w-v)/v if v and w is not None else None,'Variance (pp)':diff(rate(x,k),rate(y,k))})
    st.caption('Amounts in '+('S$B' if scale==1000 else 'S$M')+'. Partial or missing values suppress comparison. DH mapping uses the published comparable field.'); st.dataframe(pd.DataFrame(rows),hide_index=True)
    trend=[]
    for r in snap[snap.tranche.isin([current.tranche,snap.loc[snap.id==base,'tranche'].iloc[0]])].itertuples():
        p=df[(df.snapshot_id==r.id)&(df.comparable==g)]; trend.append({'Tranche':r.tranche,'Stage':f'Y{r.year}{r.half}','Utilisation':rate(p,indicator)})
    t=pd.DataFrame(trend); t['Utilisation']=pd.to_numeric(t.Utilisation,errors='coerce'); st.plotly_chart(px.line(t,x='Stage',y='Utilisation',color='Tranche',markers=True),use_container_width=True)
