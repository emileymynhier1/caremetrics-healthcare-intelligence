"""Transparent descriptive analytics. No clinical risk adjustment or causal inference."""
import math, statistics
from collections import Counter
from sqlalchemy import text
from backend.db import engine

def rows(sql,params=None):
    with engine.connect() as c:return [dict(r._mapping) for r in c.execute(text(sql),params or {})]
def one(sql,params=None):return rows(sql,params)[0]
def gap(value,reference,direction):
    if value is None or reference is None:return {'absolute':None,'relative_percent':None,'unfavorable':None}
    delta=value-reference
    return {'absolute':delta,'relative_percent':None if reference==0 else delta/abs(reference)*100,'unfavorable':delta>0 if direction=='lower' else delta<0}
def describe(values):
    v=sorted(x for x in values if x is not None)
    if not v:return {'n':0,'mean':None,'median':None,'min':None,'max':None,'stddev':None}
    return {'n':len(v),'mean':statistics.mean(v),'median':statistics.median(v),'min':v[0],'max':v[-1],'stddev':statistics.stdev(v) if len(v)>1 else None}
def percentile(value,values,direction):
    v=[x for x in values if x is not None]
    if value is None or not v:return None
    below=sum(x<value for x in v);ties=sum(x==value for x in v)
    p=100*(below+.5*ties)/len(v)
    return 100-p if direction=='lower' else p

def midranks(values):
    """Calculate the higher-is-favorable rank once per distinct numeric value."""
    counts = Counter(x for x in values if x is not None)
    total, below, ranks = sum(counts.values()), 0, {}
    for value, ties in sorted(counts.items()):
        ranks[value] = 100 * (below + .5 * ties) / total
        below += ties
    return ranks

def performance(ccn=None,state=None,category=None,measure_id=None,period_id=None,system=None,limit=1000,offset=0):
    filters=[];params={'limit':limit,'offset':offset}
    for key,value in [('ccn',ccn),('state',state),('category',category),('measure_id',measure_id),('period_id',period_id),('system',system)]:
        if value:filters.append(key+'=:'+key);params[key]=value
    where=' WHERE '+' AND '.join(filters) if filters else ''
    total=one('SELECT COUNT(*) AS n FROM analytics_performance'+where,params)['n']
    data=rows('SELECT * FROM analytics_performance'+where+' ORDER BY hospital_name,category,measure_id,period_id,ccn,id LIMIT :limit OFFSET :offset',params)
    for r in data:r.pop('payload',None)
    return {'total':total,'rows':data}

def comparison(mid,pid=None,state='CA',system=None,ccns=None):
    if pid is None:
        found=rows('SELECT period_id FROM analytics_performance WHERE measure_id=:m ORDER BY end_date DESC NULLS LAST,period_id DESC LIMIT 1',{'m':mid})
        if not found:return {'rows':[],'statistics':describe([]),'official':[],'period_id':None}
        pid=found[0]['period_id']
    p={'m':mid,'p':pid};where=' WHERE measure_id=:m AND period_id=:p'
    if state:where+=' AND state=:s';p['s']=state
    if system:where+=' AND system=:system';p['system']=system
    data=rows('SELECT ccn,hospital_name,state,system,value,value_status,footnote,comparison,unit,direction,hospital_type FROM analytics_performance'+where+' ORDER BY hospital_name,ccn',p)
    if ccns:data=[r for r in data if r['ccn'] in ccns]
    values=[r['value'] for r in data];stats=describe(values)
    ranks=midranks(values)
    for r in data:
        r['gap']=gap(r['value'],stats['mean'],r['direction'])
        rank=ranks.get(r['value'])
        r['percentile']=100-rank if rank is not None and r['direction']=='lower' else rank
        r['outlier']=bool(r['value'] is not None and stats['n']>=20 and stats['stddev'] and abs(r['value']-stats['mean'])>3*stats['stddev'])
    official=rows('SELECT b.*,s.landing_page FROM fact_benchmark b JOIN source_snapshot s ON s.snapshot_id=b.snapshot_id WHERE measure_id=:m AND period_id=:p AND geography IN (:s,\'US\') AND s.retrieved_at=(SELECT MAX(s2.retrieved_at) FROM source_snapshot s2 WHERE s2.dataset_id=s.dataset_id)',{**p,'s':state or 'US'})
    return {'measure_id':mid,'period_id':pid,'rows':data,'statistics':stats,'official':official,'method':'Unweighted mean of numeric facility values in selected cohort, including the selected facility only if eligible and numeric. Exact measure and reporting period. Not a CMS benchmark.','percentile_method':'Midrank empirical percentile; 100 is favorable. Descriptive, not a clinical ranking or significance test.'}

def history(ccn,mid):
    data=rows('''WITH ranked AS (
      SELECT f.period_id,p.start_date,p.end_date,f.value,m.unit,
        ROW_NUMBER() OVER (PARTITION BY f.ccn,f.measure_id,f.period_id ORDER BY s.retrieved_at DESC,f.id) AS rn
      FROM fact_hospital_performance f JOIN source_snapshot s ON s.snapshot_id=f.snapshot_id
      JOIN dim_measure m ON m.measure_id=f.measure_id JOIN dim_reporting_period p ON p.period_id=f.period_id
      WHERE f.ccn=:c AND f.measure_id=:m)
      SELECT period_id,start_date,end_date,value,unit FROM ranked WHERE rn=1 ORDER BY end_date''',{'c':ccn,'m':mid})
    non_overlapping=len(data)>1 and all(a['end_date'] and b['start_date'] and a['end_date']<b['start_date'] for a,b in zip(data,data[1:]))
    return {'rows':data,'period_change':None,'comparability_reviewed':False,'message':'No comparable, non-overlapping historical observations are available in the loaded release.' if not non_overlapping else 'Candidate periods only. Stable specifications, population, risk model and baseline have not been reviewed; change and SPC remain disabled.','spc':spc([])}
def spc(values, *, analyst_reviewed=False, stable_definition=False, independent_observations=False):
    if not all([analyst_reviewed, stable_definition, independent_observations]):return {'eligible':False,'reason':'Requires explicit analyst review of stable definitions and independent observations; count and date order alone are insufficient.'}
    if len(values)<20 or any(v is None for v in values):return {'eligible':False,'reason':'Requires at least 20 comparable, non-overlapping sequential observations with stable definitions and no missing values.'}
    center=statistics.mean(values);mr=statistics.mean(abs(b-a) for a,b in zip(values,values[1:]));sigma=mr/1.128
    return {'eligible':True,'method':'Exploratory individuals chart; moving-range estimate. Review independence and process stability.','center':center,'lower':center-3*sigma,'upper':center+3*sigma}
