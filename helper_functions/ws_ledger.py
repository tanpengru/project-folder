"""Verified WS ledger, independent of workbook snapshot replacement. SGD million."""
import sqlite3, uuid, math, json, io
from datetime import date, datetime
import pandas as pd
import streamlit as st
import plotly.express as px

TYPES=['Opening WS','External top-up','DH return','Allocation to DH','Withdrawal']
FIELDS=['tranche','kind','effective_date','approval_date','dh','fi_id','origin','category','fund_source','approved','amount','reference','remarks']

def init(connect):
    with connect() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS ws_ledger_v73(id TEXT PRIMARY KEY,tranche TEXT NOT NULL,kind TEXT NOT NULL,effective_date TEXT NOT NULL,approval_date TEXT,dh TEXT,fi_id TEXT,origin TEXT,category TEXT,fund_source TEXT,approved REAL,amount REAL NOT NULL,reference TEXT NOT NULL,remarks TEXT,status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS ws_ledger_audit_v73(id TEXT PRIMARY KEY,at TEXT,action TEXT,payload TEXT);
        CREATE INDEX IF NOT EXISTS ws_ledger_stage_v73 ON ws_ledger_v73(tranche,effective_date,status);''')

def validate(r):
    if not str(r['tranche']).strip() or r['kind'] not in TYPES: raise ValueError('Tranche and valid transaction type required')
    date.fromisoformat(str(r['effective_date']))
    if r.get('approval_date'): date.fromisoformat(str(r['approval_date']))
    if not math.isfinite(float(r['amount'])) or float(r['amount'])<=0: raise ValueError('Positive transferred amount required')
    if r.get('approved') is not None and (not math.isfinite(float(r['approved'])) or float(r['approved'])<float(r['amount'])): raise ValueError('Approved amount must cover transfer')
    if r['kind'] in ('DH return','Allocation to DH') and not str(r.get('dh','')).strip(): raise ValueError('Receiving or returning DH required')
    if not str(r['reference']).strip(): raise ValueError('Source reference required')

def add(connect, records):
    with connect() as c:
        c.execute('BEGIN IMMEDIATE')
        for r in records:
            validate(r)
            if r.get('fi_id') and not c.execute('SELECT 1 FROM fi_master_v7 WHERE id=? AND tranche=?',(r['fi_id'],r['tranche'])).fetchone(): raise ValueError('FI ID does not belong to tranche')
            if c.execute('SELECT 1 FROM ws_ledger_v73 WHERE tranche=? AND kind=? AND effective_date=? AND COALESCE(dh,\'\')=? AND amount=? AND status!=\'Voided\'',(r['tranche'],r['kind'],r['effective_date'],r.get('dh',''),r['amount'])).fetchone(): raise ValueError('Possible duplicate transaction; review existing ledger')
            rid=uuid.uuid4().hex
            c.execute('INSERT INTO ws_ledger_v73 VALUES ('+','.join(['?']*15)+')',(rid,*[r.get(k) for k in FIELDS],'Pending'))
            audit(c,'Create',dict(id=rid,**r))

def audit(c,action,payload):
    c.execute('INSERT INTO ws_ledger_audit_v73 VALUES (?,?,?,?)',(uuid.uuid4().hex,datetime.now().isoformat(),action,json.dumps(payload,default=str)))

def change(connect,ids,status,reason):
    if not reason.strip(): raise ValueError('Review reason required')
    with connect() as c:
        c.execute('BEGIN IMMEDIATE')
        for rid in ids:
            old=c.execute('SELECT status FROM ws_ledger_v73 WHERE id=?',(rid,)).fetchone()
            if not old or old[0]=='Voided' or (status=='Verified' and old[0]!='Pending'): raise ValueError('Invalid status transition')
            c.execute('UPDATE ws_ledger_v73 SET status=? WHERE id=?',(status,rid)); audit(c,status,dict(id=rid,previous=old[0],reason=reason))
        if status=='Verified':
            for tr, in c.execute('SELECT DISTINCT tranche FROM ws_ledger_v73 WHERE status=\'Verified\'').fetchall():
                if c.execute("SELECT COUNT(*) FROM ws_ledger_v73 WHERE tranche=? AND kind='Opening WS' AND status='Verified'",(tr,)).fetchone()[0]>1: raise ValueError('Only one verified opening pool per tranche')

def totals(records):
    sums={k:sum(float(r['amount']) for r in records if r['kind']==k) for k in TYPES}
    opening=any(r['kind']=='Opening WS' for r in records)
    pool=sums['Opening WS']+sums['External top-up']+sums['DH return']-sums['Withdrawal'] if opening else None
    return dict(original=sums['Opening WS'] if opening else None,external=sums['External top-up'],returns=sums['DH return'],withdrawals=sums['Withdrawal'],gross=sums['Allocation to DH'],net=sums['Allocation to DH']-sums['DH return'],pool=pool,remaining=pool-sums['Allocation to DH'] if pool is not None else None,envelope_change=sums['External top-up']-sums['Withdrawal'])

def load(connect):
    with connect() as c: return pd.read_sql_query('SELECT * FROM ws_ledger_v73 ORDER BY effective_date,id',c)

def ui(connect):
    st.subheader('White Space Transaction Ledger')
    st.caption('Amounts in S$ million. Only verified entries enter ledger analytics. Correct errors by voiding and replacing, not overwriting.')
    with st.expander('Add transaction',expanded=True):
        with st.form('ws73_add'):
            tr=st.text_input('RIE tranche','RIE2025'); kind=st.selectbox('Transaction type',TYPES); dt=st.date_input('Effective date'); approval=st.text_input('Approval date (YYYY-MM-DD, optional)'); dh=st.text_input('Receiving / returning DH'); fi=st.text_input('FI master ID (optional)'); origin=st.text_input('Funding origin'); cat=st.selectbox('WS category',['Unspecified','Full-Scale','Kickstarter','Other']); fund=st.selectbox('Fund source',['Unknown','NR Fund','Min Voted']); approved=st.text_input('Approved amount (optional)'); amount=st.number_input('Transferred amount',min_value=0.,format='%.6f'); ref=st.text_input('Source workbook / worksheet / row or approval reference'); remarks=st.text_area('Remarks')
            if st.form_submit_button('Save pending transaction'):
                try: add(connect,[dict(zip(FIELDS,[tr.strip(),kind,str(dt),approval,dh,fi,origin,cat,fund,float(approved) if approved.strip() else None,amount,ref,remarks]))]); st.success('Pending transaction saved')
                except Exception as e: st.error(str(e))
    with st.expander('Bulk import transaction CSV'):
        st.download_button('Download import template',','.join(FIELDS)+'\n','ws_transactions_template.csv')
        f=st.file_uploader('CSV transaction ledger (explicit transaction rows only)',type=['csv'],key='ws73_csv')
        if f:
            try:
                df=pd.read_csv(f).fillna(''); st.dataframe(df,hide_index=True)
                if st.button('Import as pending',key='ws73_import'):
                    records=df[FIELDS].to_dict('records')
                    for r in records: r['approved']=float(r['approved']) if str(r['approved']).strip() else None; r['amount']=float(r['amount'])
                    add(connect,records); st.success('Imported pending records')
            except Exception as e: st.error(str(e))
    df=load(connect)
    if df.empty: st.info('No transactions recorded yet. Historical snapshot figures remain available in the dashboard.'); return
    tr=st.selectbox('Filter tranche',['All']+sorted(df.tranche.unique()),key='ws73_filter'); status=st.selectbox('Status',['Pending','Verified','Voided','All'],key='ws73_status'); d=df[(df.tranche==tr)|(tr=='All')]; d=d[(d.status==status)|(status=='All')]
    options=d[d.status!='Voided'].id.tolist(); all_rows=st.checkbox('Select all displayed active transactions',key='ws73_all'); ids=options if all_rows else st.multiselect('Select transactions',options,format_func=lambda x: str(d.loc[d.id==x,['effective_date','kind','amount']].iloc[0].tolist()),key='ws73_ids')
    st.dataframe(d,hide_index=True); reason=st.text_input('Verification / void reason',key='ws73_reason'); a,b=st.columns(2)
    for col,label,target in [(a,'Verify selected','Verified'),(b,'Void selected','Voided')]:
        if col.button(label,disabled=not ids or not reason.strip(),key='ws73_'+target):
            try: change(connect,ids,target,reason); st.rerun()
            except Exception as e: st.error(str(e))
    st.download_button('Export ledger',df.to_csv(index=False),'ws_ledger.csv')
    with connect() as c: log=pd.read_sql_query('SELECT * FROM ws_ledger_audit_v73 ORDER BY at DESC',c)
    st.download_button('Export audit trail',log.to_csv(index=False),'ws_ledger_audit.csv')

def dashboard(connect):
    st.subheader('Verified WS transaction analytics')
    df=load(connect); df=df[df.status=='Verified']
    if df.empty: st.info('No verified ledger transactions. Use the historical snapshot charts above.'); return
    tr=st.selectbox('Ledger tranche',sorted(df.tranche.unique()),key='ws73_dash_tr'); d=df[df.tranche==tr]; cutoff=st.date_input('Ledger as at',value=date.fromisoformat(d.effective_date.max()),key='ws73_cutoff'); d=d[d.effective_date<=str(cutoff)]
    t=totals(d.to_dict('records')); st.caption('Ledger-only totals; historical snapshot values are not added. Completeness depends on verified transaction coverage.')
    cols=st.columns(4)
    for col,k,label in zip(cols,['original','external','pool','remaining'],['Original WS','External top-ups','Adjusted pool','Remaining WS']): col.metric(label,'N/A' if t[k] is None else f"S${t[k]:,.2f}M")
    cols=st.columns(4)
    for col,k,label in zip(cols,['returns','gross','net','envelope_change'],['DH returns','Gross transfers','Net transfers','Net external WS funding']): col.metric(label,f"S${t[k]:,.2f}M")
    if t['remaining'] is None or t['remaining']<0: st.warning('Opening pool missing or negative reserve: reconcile ledger coverage.')
    trend=[]
    for dt in sorted(d.effective_date.unique()): trend.append(dict(Date=dt,**totals(d[d.effective_date<=dt].to_dict('records'))))
    if trend:
        x=pd.DataFrame(trend); basis=st.radio('Ledger trend basis',['Amount','Percentage of adjusted pool'],horizontal=True,key='ws73_basis'); keys=st.multiselect('Ledger indicators',['original','external','returns','pool','gross','net','remaining'],default=['pool','gross','remaining'],key='ws73_ind')
        if basis!='Amount':
            denom=pd.to_numeric(x.pool,errors='coerce'); denom=denom.where(denom>0)
            for k in keys: x[k]=100*pd.to_numeric(x[k],errors='coerce')/denom
        if keys: st.plotly_chart(px.line(x,x='Date',y=keys,markers=True,labels={'value':'S$ million' if basis=='Amount' else '%'}),use_container_width=True)
        a=d[d.kind.isin(['Allocation to DH','DH return'])].copy(); a['Net']=a.amount.where(a.kind=='Allocation to DH',-a.amount)
        if not a.empty: st.plotly_chart(px.bar(a.groupby('dh',as_index=False).Net.sum(),x='Net',y='dh',orientation='h',labels={'Net':'Net transfer (S$M)','dh':'DH'}),use_container_width=True)
    with connect() as c:
        snap=c.execute('SELECT s.report_date,s.ws FROM snapshots s JOIN published_v7 p ON p.snapshot_id=s.id WHERE s.tranche=? AND s.report_date=?',(tr,str(cutoff))).fetchone()
    if snap and snap[1] is not None and t['remaining'] is not None: st.metric('Ledger less reported central reserve',f"S${t['remaining']-snap[1]:,.2f}M")
    else: st.caption('No same-date reported reserve available for independent reconciliation.')
