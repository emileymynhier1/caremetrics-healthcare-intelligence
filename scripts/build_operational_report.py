"""Create a reproducible report about an explicitly synthetic ED flow scenario."""
import json
from reportlab.platypus import SimpleDocTemplate,Paragraph,PageBreak,Image
from reportlab.lib.utils import ImageReader
from backend.db import ROOT
from backend.reports import styles,table,footer
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    out=ROOT/'operational-case';e=json.loads((out/'evidence.json').read_text());v=json.loads((ROOT/'reports/operational-verification.json').read_text())
    rows=e['shift_metrics'];s=styles();s['BodyCM'].fontSize=10;s['BodyCM'].leading=14
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'text.color':'#173345','axes.labelcolor':'#516b79','xtick.color':'#516b79','ytick.color':'#516b79'})
    fig,ax=plt.subplots(figsize=(8.7,3.4));labels=[r['label'].split(' (')[0] for r in rows];vals=[r['median_wait_minutes'] for r in rows]
    bars=ax.barh(labels,vals,color=['#98afb9','#98afb9','#087478','#98afb9'],height=.55);ax.invert_yaxis();ax.set_xlim(0,80);ax.set_xlabel('Median arrival-to-clinician minutes');ax.xaxis.grid(True,color='#e4ecef');ax.set_axisbelow(True)
    for bar,val,r in zip(bars,vals,rows):ax.text(val+1,bar.get_y()+bar.get_height()/2,f"{val:.1f} (n={r['numeric_wait_n']:,})",va='center',fontsize=9)
    fig.tight_layout();fig.savefig(out/'wait-by-shift.png',dpi=180);plt.close(fig)
    story=[]
    def p(t):story.append(Paragraph(t,s['BodyCM']))
    def h(t):story.append(Paragraph(t,s['HeadingCM']))
    story.append(Paragraph('Emergency department flow',s['TitleCM']));h('Synthetic operational scenario | January-March 2026')
    p('Question: How can an analyst compare arrival-to-clinician waits across shifts while preserving denominator definitions, invalid records and reproducible SQL? Every encounter, timestamp and shift identifier in this case is generated. No hospital or patient is represented.')
    p(f"The generator produced {v['source_rows']:,} source rows. Validation accepted {v['accepted_encounters']:,} encounters and quarantined {v['quarantined_rows']} rows. The afternoon shift has a 65.2-minute median wait among 1,619 encounters with an observed clinician timestamp. This difference is deliberately encoded in the scenario, not discovered evidence about real care.")
    path=str(out/'wait-by-shift.png');width,height=ImageReader(path).getSize()
    story.append(Image(path,width=528,height=528*height/width))
    story.append(table(['Shift','Arrivals','Numeric wait n','Median min','90th pct min'],[[r['label'].split(' (')[0],f"{r['arrivals']:,}",f"{r['numeric_wait_n']:,}",f"{r['median_wait_minutes']:.1f}",f"{r['p90_wait_minutes']:.1f}"] for r in rows],[136,90,106,94,102],s))
    h('Executive interpretation')
    p('A real operational review could first check timestamp reliability and shift assignment, then inspect demand, acuity, staffing and downstream bed availability. These fixtures establish analytical behavior only. They cannot estimate a staffing requirement, real delay, financial benefit or causal improvement.')
    story.append(PageBreak());story.append(Paragraph('Definitions and analytical method',s['TitleCM']))
    story.append(table(['Metric','Definition and denominator'],[
        ['Arrival-to-clinician wait','Clinician timestamp minus arrival. Median and mean use encounters with a valid clinician timestamp. Left-before-seen encounters remain in arrivals but have no numeric wait.'],
        ['90th percentile wait','Nearest-rank observation at ceil(0.90 x numeric n), calculated within each shift using SQL window ranks.'],
        ['ED length of stay','Departure minus arrival. This is an operational timestamp duration, not the CMS OP_18 measure. No equivalence is asserted.'],
        ['Boarding duration','Departure minus admission decision, among admitted encounters with both timestamps. A 240-minute scenario threshold illustrates investigation logic only.'],
        ['Left before seen','Flagged encounters / all accepted arrivals in the shift. This generated flag is not an externally validated clinical disposition.'],
        ['Rolling daily volume','Mean of the current and preceding six observed daily rows. The output discloses observed_days_in_window; initial windows have fewer than seven days.']],[145,383],s))
    h('SQL and dimensional modeling')
    p('An encounter fact joins the four-row shift dimension. shift_metrics.sql uses common table expressions, conditional aggregation, ROW_NUMBER and COUNT OVER for medians and nearest-rank percentiles. daily_volume.sql demonstrates a bounded rolling window. boarding_cohorts.sql keeps its admitted population separate.')
    h('Executed checks')
    p('Tests reconcile accepted plus quarantined rows to the source count, independently calculate medians from original timestamps, check the first and eighth rolling windows, and ensure a left-before-seen wait stays null. An executed EXPLAIN QUERY PLAN uses ix_operational_shift_wait for a shift-filtered wait query. An index plan is not a production latency or scalability claim.')
    h('Data lineage and separation')
    p(f"Seed: {v['seed']}. Source: synthetic/encounters.csv and shifts.csv. SHA-256 of encounters.csv: {v['source_sha256']}. Database: data/processed/synthetic-operations.db. No CMS facility identifier or clinical fact table is joined. Rebuild with python -m scripts.build_operational_case, then python -m scripts.build_operational_report.")
    story.append(PageBreak());story.append(Paragraph('Investigation and quality plan',s['TitleCM']))
    story.append(table(['Step','Proposed local investigation'],[
        ['Confirm the finding','Validate event definitions, time zones, source-system clocks, missingness and cohort assignment before comparing shifts.'],
        ['Collect additional context','Obtain authorized arrival intensity, acuity, staffing/skill mix, treatment-space use and downstream bed availability. These variables are absent here.'],
        ['Involve appropriate roles','Simulated roles: ED operations lead, clinical informatics analyst, nursing, patient access, bed management and data engineering. No stakeholder was consulted.'],
        ['Choose a small test','If a real baseline supports it, define a limited workflow trial with an owner, inclusion rules and review period. No staffing change follows from this synthetic chart.'],
        ['Measure and review','Predefine a wait/process measure and balancing measures such as left-before-seen, clinician workload and equity. Review missingness and uncertainty alongside results.']],[145,383],s))
    h('Exception handling')
    p('The 29 quarantined rows include 12 duplicate encounter identifiers, six departures preceding arrival, seven missing required clinician timestamps and four unknown shift references. Raw rows and rejection reasons remain inspectable. Exceptions are excluded from all reported encounter metrics. No automatic imputation or silent identity repair occurs.')
    h('Limitations')
    p('The scenario intentionally assigns different shift demand and wait distributions. It omits acuity, real patient mix, seasonal effects, staffing constraints, capacity and cross-site variation. Ninety generated daily periods are not real longitudinal evidence. No statistical process-control or causal claim is made. The model is suitable for reviewing SQL, validation and metric semantics, not clinical or staffing decisions.')
    h('Reproducible evidence')
    p('Read operational-case/README.md for the case narrative, sql/ for executable queries, evidence.json for actual results and reports/operational-verification.json for row balance and the executed query plan. Tests: tests/test_operational_case.py. Generated encounter fields are synthetic and contain no patient identities.')
    SimpleDocTemplate(str(out/'operational-report.pdf'),pagesize=(612,792),leftMargin=42,rightMargin=42,topMargin=42,bottomMargin=54,title='CareMetrics | Synthetic emergency department flow',author='Emily Mynhier').build(story,onFirstPage=footer,onLaterPages=footer)
    print('Wrote synthetic operational report')


if __name__=='__main__':main()
