"""Generate case evidence, PDF brief/report, chart assets and BI star-schema extracts."""
import csv,json,io
from pathlib import Path
from datetime import datetime,timezone
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Image
from backend.db import ROOT
from backend.analytics import rows,comparison,performance
from backend.reports import styles,table,footer,text,fmt,DISCLAIMER,pdf_report
from etl.measure_catalog import catalog_entry
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
CCNS=['050133','050335','050039','050772']
MIDS=['READM_30_HF','H_COMP_1_A_P','H_HSP_RATING_9_10','H_RECMND_DY','SEP_1']
LABELS={'050133':'Adventist Rideout','050335':'Adventist Sonora','050039':'Enloe Health','050772':'Kaiser Roseville'}
SHORT={'READM_30_HF':'HF readmissions','H_COMP_1_A_P':'Nurse communication','H_HSP_RATING_9_10':'Overall rating 9-10','H_RECMND_DY':'Definitely recommend','SEP_1':'Sepsis care'}
def csvfile(path,data):
    with path.open('w',newline='') as f:
        if data:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def main():
    out=ROOT/'case-study';out.mkdir(exist_ok=True);bi=ROOT/'bi';(bi/'data').mkdir(exist_ok=True)
    facts=rows("SELECT * FROM analytics_performance WHERE ccn IN ('050133','050335','050039','050772') ORDER BY ccn,measure_id")
    for r in facts:r.pop('payload',None)
    comparisons={m:comparison(m) for m in MIDS};evidence=[]
    for m,c in comparisons.items():
        for ccn in CCNS:
            f=next(r for r in facts if r['ccn']==ccn and r['measure_id']==m);us=next((r['value'] for r in c['official'] if r['geography']=='US'),None);ca=next((r['value'] for r in c['official'] if r['geography']=='CA'),None)
            evidence.append(dict(ccn=ccn,hospital=LABELS[ccn],measure_id=m,measure=SHORT[m],period_id=f['period_id'],unit=f['unit'],direction=f['direction'],hospital_value=f['value'],official_us=us,official_ca=ca,ca_facility_mean=c['statistics']['mean'],ca_numeric_facilities=c['statistics']['n'],gap_to_us=f['value']-us if f['value'] is not None and us is not None else None))
    counts={k:rows(q)[0]['n'] for k,q in {'directory_facilities':'SELECT COUNT(*) n FROM dim_hospital','analyzed_facilities':'SELECT COUNT(DISTINCT ccn) n FROM fact_hospital_performance','facts':'SELECT COUNT(*) n FROM fact_hospital_performance','measures':'SELECT COUNT(*) n FROM dim_measure','benchmarks':'SELECT COUNT(*) n FROM fact_benchmark','quarantined':'SELECT COUNT(*) n FROM fact_data_quality WHERE severity=\'error\'','null_facts':'SELECT COUNT(*) n FROM fact_hospital_performance WHERE value IS NULL','ca_facilities':'SELECT COUNT(*) n FROM dim_hospital WHERE state=\'CA\'','unmatched_ccns':'SELECT COUNT(DISTINCT ccn) n FROM fact_data_quality WHERE severity=\'error\''}.items()}
    manifests=json.loads((ROOT/'data/processed/manifest.json').read_text());counts.update(datasets=len(manifests),source_rows=sum(x['rows'] for x in manifests))
    coverage=[{'ccn':c,'hospital':LABELS[c],'rows':sum(r['ccn']==c for r in facts),'numeric':sum(r['ccn']==c and r['value'] is not None for r in facts)} for c in CCNS]
    payload={'counts':counts,'evidence':evidence,'coverage':coverage,'facts':facts,'sources':manifests,'measures':rows('SELECT * FROM dim_measure ORDER BY category,measure_id'),'quality':rows('SELECT rule,severity,COUNT(*) count FROM fact_data_quality GROUP BY rule,severity')}
    payload['measures']=[catalog_entry(m) for m in payload['measures']]
    (out/'evidence.json').write_text(json.dumps(payload,indent=2));csvfile(out/'benchmark-evidence.csv',evidence);csvfile(out/'facility-performance.csv',facts)
    for name,q in {'dim_hospital':"SELECT * FROM current_hospital WHERE state='CA'",'dim_measure':'SELECT * FROM dim_measure','dim_reporting_period':'SELECT * FROM dim_reporting_period','fact_hospital_performance':"SELECT f.* FROM current_performance f JOIN current_hospital h ON f.ccn=h.ccn WHERE h.state='CA'",'fact_benchmark':"SELECT * FROM fact_benchmark WHERE geography IN ('CA','US')",'source_snapshot':'SELECT * FROM source_snapshot'}.items():
        data=rows(q)
        for r in data:r.pop('payload',None)
        csvfile(bi/'data'/(name+'.csv'),data)
    csvfile(bi/'data/fact_data_quality.csv',payload['quality'])
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#d2dee5','text.color':'#17384f','axes.labelcolor':'#597585','xtick.color':'#597585','ytick.color':'#597585'})
    for m in MIDS:
        e=[r for r in evidence if r['measure_id']==m];fig,ax=plt.subplots(figsize=(9,4.2));vals=[r['hospital_value'] for r in e];bars=ax.barh([r['hospital'] for r in e],vals,color=['#087e83','#335d76','#9aafb9','#9aafb9'],height=.52);ax.invert_yaxis();ax.set_xlim(0,(100 if m!='READM_30_HF' else 30));ax.axvline(e[0]['official_us'],color='#b77b35',linestyle='--',linewidth=1.5,label=f"Official CMS US {fmt(e[0]['official_us'])}%");ax.set_xlabel('Published percentage (%)');ax.set_title(SHORT[m],loc='left',fontweight='bold',pad=18);ax.xaxis.grid(True,color='#e6ecef');ax.set_axisbelow(True)
        for bar,val in zip(bars,vals):ax.text(val+.5,bar.get_y()+bar.get_height()/2,fmt(val)+'%',va='center',fontweight='bold')
        ax.legend(loc='lower right',bbox_to_anchor=(1,1.01),borderaxespad=0,frameon=False,fontsize=9);fig.tight_layout();fig.savefig(out/(m+'.png'),dpi=180,bbox_inches='tight');plt.close(fig)
    from scripts.build_clinical_reports import main as build_reports
    build_reports()
    for k in ['executive','benchmark','experience','quality','initiative']:(ROOT/'reports'/(k+'-sample.pdf')).write_bytes(pdf_report(k,'050133',public_sample=True))
    print(json.dumps(counts,indent=2));print('Case study and star extracts written')
if __name__=='__main__':main()
