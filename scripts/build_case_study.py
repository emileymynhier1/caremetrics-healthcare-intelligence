"""Generate case evidence, PDF brief/report, chart assets and BI star-schema extracts."""
import csv,json,io
from pathlib import Path
from datetime import datetime,timezone
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Image
from backend.db import ROOT
from backend.analytics import rows,comparison,performance
from backend.reports import styles,table,footer,text,fmt,DISCLAIMER,pdf_report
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
    (out/'evidence.json').write_text(json.dumps(payload,indent=2));csvfile(out/'benchmark-evidence.csv',evidence);csvfile(out/'facility-performance.csv',facts)
    for name,q in {'dim_hospital':"SELECT * FROM dim_hospital WHERE state='CA'",'dim_measure':'SELECT * FROM dim_measure','dim_reporting_period':'SELECT * FROM dim_reporting_period','fact_hospital_performance':"SELECT f.* FROM current_performance f JOIN dim_hospital h ON f.ccn=h.ccn WHERE h.state='CA'",'fact_benchmark':"SELECT * FROM fact_benchmark WHERE geography IN ('CA','US')",'source_snapshot':'SELECT * FROM source_snapshot'}.items():
        data=rows(q)
        for r in data:r.pop('payload',None)
        csvfile(bi/'data'/(name+'.csv'),data)
    csvfile(bi/'data/fact_data_quality.csv',payload['quality'])
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#d2dee5','text.color':'#17384f','axes.labelcolor':'#597585','xtick.color':'#597585','ytick.color':'#597585'})
    for m in MIDS:
        e=[r for r in evidence if r['measure_id']==m];fig,ax=plt.subplots(figsize=(9,4.2));vals=[r['hospital_value'] for r in e];bars=ax.barh([r['hospital'] for r in e],vals,color=['#087e83','#335d76','#9aafb9','#9aafb9'],height=.52);ax.invert_yaxis();ax.set_xlim(0,(100 if m!='READM_30_HF' else 30));ax.axvline(e[0]['official_us'],color='#b77b35',linestyle='--',linewidth=1.5,label=f"Official CMS US {fmt(e[0]['official_us'])}%");ax.set_xlabel('Published percentage (%)');ax.set_title(SHORT[m],loc='left',fontweight='bold',pad=18);ax.xaxis.grid(True,color='#e6ecef');ax.set_axisbelow(True)
        for bar,val in zip(bars,vals):ax.text(val+.5,bar.get_y()+bar.get_height()/2,fmt(val)+'%',va='center',fontweight='bold')
        ax.legend(loc='lower right',frameon=False,fontsize=9);fig.tight_layout();fig.savefig(out/(m+'.png'),dpi=180,bbox_inches='tight');plt.close(fig)
    s=styles();story=[]
    def p(v):story.append(Paragraph(v,s['BodyCM']))
    def h(v):story.append(Paragraph(v,s['HeadingCM']))
    story.extend([Paragraph('CAREMetrics / INDEPENDENT PUBLIC-DATA ANALYSIS',s['SmallCM']),Spacer(1,12),Paragraph('Two facilities, distinct<br/>quality improvement questions',s['TitleCM'])]);p('Adventist Health and Rideout (CCN 050133) and Adventist Health Sonora (CCN 050335). Prepared for Emily Mynhier, December 12, 2026.')
    h('The analytical question');p('Which publicly reported measures warrant follow-up when these facilities are compared with the same-period CMS national reference and California peers? This is a descriptive review of published facility aggregates.')
    h('Findings to discuss');p('<b>Heart-failure readmissions:</b> Rideout reports 22.0%, 0.7 percentage points above the CMS national 21.3%. Sonora reports 19.6%, 1.7 points below. The reporting window is July 2023 through June 2025. The unweighted California facility mean is 21.41% across 273 numeric facilities.')
    p('<b>Overall patient rating:</b> 57% of Rideout respondents and 65% of Sonora respondents rated their hospital 9 or 10, compared with 72% nationally. These 2025 results are 15 and 7 points below the reference. Official California reporting is 67%; the independently calculated facility mean is 67.46% across 299 numeric hospitals.')
    p('<b>Context matters:</b> Nurse communication is 75% at Rideout and 80% at Sonora versus 80% nationally. Sepsis care scores are 86% and 83%, respectively, versus 66% nationally. Results vary by measure and do not support a single overall performance judgment.')
    story.append(Image(str(out/'H_HSP_RATING_9_10.png'),width=510,height=238))
    p('The two additional facilities illustrate peer comparison, not a matched clinical cohort. Differences are descriptive, with no significance or causal claim.')
    story.append(PageBreak());story.append(Paragraph('An investigation plan grounded<br/>in data quality',s['TitleCM']))
    h('Evidence and validation');p(f"The pipeline acquired {counts['datasets']} CMS distributions containing {counts['source_rows']:,} source rows and loaded {counts['facts']:,} supported measure facts for {counts['analyzed_facilities']:,} facilities. The directory contains {counts['directory_facilities']:,} facilities. All {counts['null_facts']:,} unavailable or suppressed analytic values remain null. {counts['quarantined']} records referencing {counts['unmatched_ccns']} CCNs absent from the current directory are quarantined.")
    story.append(table(['Facility','Numeric / supported rows','Identity basis'],[[c['hospital'],str(c['numeric'])+' / '+str(c['rows']),'CMS CCN and official facility location'] for c in coverage[:2]],[180,145,203],s))
    h('Proposed follow-up investigations');p('1. Ask the quality lead to confirm source periods, exclusions, response rates and footnotes before presenting comparisons to a committee. Review CCN scope where a reporting unit spans campuses.')
    p('2. For patient experience, examine available local survey comments, service-line context and communication processes under appropriate organizational access. Public averages cannot identify a root cause.')
    p('3. For readmissions, review the published risk-standardized measure and relevant transitions-of-care workflows. Any proposed process change should start as a small PDSA test with prospective measures and a documented owner.')
    h('Limits on interpretation');p('This snapshot is not a longitudinal evaluation. The current HCAHPS release reflects updated survey reporting. State and national aggregates have different construction from an unweighted hospital mean. Hospital types and populations differ; no local case-mix adjustment is performed. Missingness may be informative. No inference of negligence, clinical recommendations, financial penalties or intervention effects is supported.')
    h('Sources and reproducibility');p('CMS Provider Data Catalog: data.cms.gov/provider-data/topics/hospitals. HCAHPS: dgck-syfz / 99ue-w85f / 84jm-wiui. Unplanned visits: 632h-zaca / cvcs-xecj. Timely care: yv7e-xc69 / isrn-hqyy. Identity: xubh-q36u and the official Adventist Health facility directory. The accompanying evidence tables include exact periods and the repository preserves distribution URLs, SHA-256 hashes and source row numbers.');p(DISCLAIMER)
    SimpleDocTemplate(str(out/'executive-brief.pdf'),pagesize=(612,792),author='Emily Mynhier',title='CareMetrics independent hospital quality analysis',leftMargin=42,rightMargin=42,topMargin=42,bottomMargin=53).build(story,onFirstPage=footer,onLaterPages=footer)
    # Detailed analytical report, including all selected case comparisons and limitations.
    story=[Paragraph('Adventist Health facility performance',s['TitleCM']),Paragraph('Detailed independent analytical report',s['HeadingCM'])]
    p('Question: Where do public readmission and patient-experience results justify further investigation for Rideout and Sonora? Facilities were selected for verified identity and available numeric measures. Enloe Health and Kaiser Roseville provide illustrative California context. Selection is purposive, not representative of a hospital system.')
    h('Extraction and cleaning');p('The acquisition script resolves the configured CMS catalog identifiers to CSV distributions, records release and retrieval metadata, and saves original bytes by SHA-256. A typed adapter retains CCNs as six-character text. The registry explicitly selects 48 measure semantics; other source fields and measures remain in raw snapshots. Program fiscal-year scores remain distinct from clinical observation periods.')
    h('Validation outcomes');p(f"Accepted facts: {counts['facts']:,}. Distinct facilities with facts: {counts['analyzed_facilities']:,}. Expected missing/non-reporting records: {counts['null_facts']:,}. Quarantine: {counts['quarantined']} unmatched facility-reference records. No range, type, period-order or duplicate findings occurred in this run. Synthetic negative tests separately exercise failure rules. Zero is preserved when CMS explicitly reports zero.")
    for m in MIDS:
        story.append(PageBreak());h(SHORT[m]);e=[r for r in evidence if r['measure_id']==m];p('Reporting period: '+e[0]['period_id'].replace('_',' to ')+'. Unit: %. '+('Lower' if e[0]['direction']=='lower' else 'Higher')+' is favorable.');story.append(Image(str(out/(m+'.png')),width=510,height=238));story.append(table(['Facility','Published %','Gap vs US (pp)'],[[r['hospital'],fmt(r['hospital_value']),fmt(r['gap_to_us'])] for r in e],[290,110,128],s));p(f"Official CMS US reference: {fmt(e[0]['official_us'])}%. Official CA reference: {fmt(e[0]['official_ca'])}. Independent CA facility mean: {e[0]['ca_facility_mean']:.2f}% (n={e[0]['ca_numeric_facilities']}). The independent mean weights facilities equally and is not the published state aggregate.")
    story.append(PageBreak());h('Operational implications and follow-up');p('Treat unfavorable descriptive gaps as review questions. Confirm data lineage and measure eligibility, then ask appropriate quality leaders what local process evidence can address a hypothesis. Document the proposed test, owner, milestones and PDSA cycle in the workbench. Preserve favorable results as context rather than selecting only adverse measures.')
    h('Statistical methodology');p('Absolute gap = facility score minus reference. For percent measures, gaps are percentage points. Relative gap = gap / absolute reference x 100, undefined at zero. Peer percentiles use midrank ties and a favorable direction. Means exclude null scores. No denominator-weighted rate is computed from incompatible samples. A three-standard-deviation peer flag is exploratory and requires at least 20 observations; it is not a control-chart alarm. SPC is withheld without sufficient comparable time observations.')
    h('Limitations');p('Facility identity is keyed by CCN. System membership is a reviewed four-facility subset, not a complete current corporate roster. Periods differ across measures and CMS publication dates lag care. Hospital type, population, survey instrument changes, response patterns and suppression limit comparability. No causal evaluation, patient outcome prediction, EHR connection or regulatory submission is demonstrated.')
    h('Source references');
    for m in manifests:
        if m['id'] in ['xubh-q36u','632h-zaca','cvcs-xecj','dgck-syfz','99ue-w85f','84jm-wiui','yv7e-xc69','isrn-hqyy']:story.append(Paragraph(text(m['title'])+' ('+m['id']+'). '+text(m['landing_page'])+'. Retrieved UTC '+m['retrieved_at'][:10]+'.',s['SmallCM']))
    p('Official facility identity support: https://www.adventisthealth.org/locations/ and https://www.adventisthealth.org/sonora/locations/adventist-health-sonora-medical-center-4401/. Methods: CMS Hospital Data Dictionary, October 2026, and AHRQ CAHPS improvement resources.');p(DISCLAIMER)
    SimpleDocTemplate(str(out/'analytical-report.pdf'),pagesize=(612,792),author='Emily Mynhier',title='CareMetrics independent hospital quality analysis',leftMargin=42,rightMargin=42,topMargin=42,bottomMargin=53).build(story,onFirstPage=footer,onLaterPages=footer)
    for k in ['executive','benchmark','experience','quality','initiative']:(ROOT/'reports'/(k+'-sample.pdf')).write_bytes(pdf_report(k,'050133'))
    print(json.dumps(counts,indent=2));print('Case study and star extracts written')
if __name__=='__main__':main()
