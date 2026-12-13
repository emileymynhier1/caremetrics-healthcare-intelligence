"""Publish source-linked clinical interpretation, a one-page brief and detailed report."""
import json
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph,SimpleDocTemplate,Spacer,PageBreak,Image,Table,TableStyle
from pypdf import PdfReader
from backend.db import ROOT
from backend.reports import footer,styles,table,fmt,DISCLAIMER

NAVY=colors.HexColor('#173345');TEAL=colors.HexColor('#087478');GRAY=colors.HexColor('#516b79');PALE=colors.HexColor('#edf4f5')
FINDINGS={
 'READM_30_HF':{'title':'Heart failure readmissions','matters':'Readmission reporting can motivate review of care transitions for the measure-specific population.','does_not_establish':'A statistically significant difference, preventability, a deficient transition process or an intervention effect.','additional':'CMS eligibility/risk-model detail; source bounds; authorized local transition and follow-up data; service-line and transfer context.','stakeholders':'Simulated roles: quality lead, cardiology, care management, clinical informatics and analytics.','monitor':'Prospectively track a locally defined follow-up process, an outcome and balancing workload measures. Later CMS rates require comparable specifications and non-overlapping periods.','hypothesis':'A local team could investigate whether follow-up coordination or documentation warrants a small prospective test. This is a hypothesis, not a diagnosed cause.'},
 'H_COMP_1_A_P':{'title':'Nurse communication','matters':'The adjusted top-box response reflects patients reporting that nurses always communicated well.','does_not_establish':'That every patient had poor communication, a specific staff behavior, or a causal link with another measure.','additional':'Survey mode/patient-mix model, response rates, item eligibility, authorized comments and unit-level process context.','stakeholders':'Simulated roles: patient experience lead, nursing leadership, education and quality analytics.','monitor':'If a local review supports it, pilot a communication process and measure completion, patient feedback and staff burden prospectively.','hypothesis':'Explore communication consistency, language access and handoff context; public percentages alone cannot choose among these explanations.'},
 'H_HSP_RATING_9_10':{'title':'Overall hospital rating: 9 or 10','matters':'This adjusted HCAHPS top-box measure summarizes eligible patients rating the hospital 9 or 10.','does_not_establish':'A hospital-wide clinical quality ranking, raw favorable-response counts, or the cause of a lower adjusted percentage.','additional':'Survey response context, instrument version, service-line mix, local feedback and representative qualitative review.','stakeholders':'Simulated roles: patient experience lead, nursing, operations, quality committee and informatics.','monitor':'Define a small process test after local baseline validation; track process adherence, feedback and balancing workload. Do not claim near-term CMS improvement.','hypothesis':'A local team might investigate communication, coordination and environment themes before selecting an intervention.'},
 'H_RECMND_DY':{'title':'Would definitely recommend','matters':'This adjusted top-box percentage captures the exact definitely-recommend response category.','does_not_establish':'Loyalty, future patient volumes, financial loss, or a direct causal explanation for the result.','additional':'Survey response patterns and eligibility, approved local comments, service-line context and reporting lag.','stakeholders':'Simulated roles: patient experience, service-line operations, quality analytics and communications.','monitor':'Use a prospectively defined process and balancing measures if a local investigation identifies a testable change. Reassess only comparable survey periods.','hypothesis':'Investigate whether care coordination themes recur in authorized local feedback; do not infer a specific process failure from the aggregate.'},
 'SEP_1':{'title':'Appropriate sepsis bundle care','matters':'A published process measure describes compliance with the specified eligible sepsis-care bundle.','does_not_establish':'Lower mortality, better care for every patient, or that the process causes favorable results in other domains.','additional':'Measure specification, eligible sample, exclusions, abstraction practices and local process reliability information.','stakeholders':'Simulated roles: sepsis quality lead, emergency/inpatient clinical teams, abstraction and clinical informatics.','monitor':'Review process reliability and balancing measures with clinical leads; preserve the favorable descriptive context without claiming an achieved intervention.','hypothesis':'A local review could examine process reliability and data abstraction before deciding whether additional improvement testing is appropriate.'},
}


def paragraph(canvas,text,x,top,width,size=10,color=GRAY,bold=False,max_height=None):
    p=Paragraph(text,ParagraphStyle('draw',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=size*1.38,textColor=color))
    _,height=p.wrap(width,1000)
    if max_height is not None:assert height<=max_height,(text,height,max_height)
    p.drawOn(canvas,x,top-height)
    return top-height


def brief(evidence,out):
    rows={r['measure_id']:r for r in evidence['evidence'] if r['ccn']=='050133'}
    c=canvas.Canvas(str(out/'executive-brief.pdf'),pagesize=(612,792));c.setTitle('CareMetrics | California hospital quality review');c.setAuthor('Emily Mynhier')
    c.setFillColor(TEAL);c.rect(40,747,24,4,fill=1,stroke=0)
    paragraph(c,'CAREMetrics / HEALTHCARE QUALITY ANALYSIS',74,754,490,9,TEAL,True)
    paragraph(c,'Readmissions and patient experience',40,722,532,24,NAVY,True)
    paragraph(c,'A focused public-data review of Adventist Health and Rideout (CCN 050133), with Sonora, Enloe Health and Kaiser Roseville as illustrative California context.',40,679,532,10,GRAY,max_height=45)
    featured=[('READM_30_HF','HF READMISSIONS'),('H_HSP_RATING_9_10','ADJUSTED HOSPITAL RATING'),('SEP_1','SEPSIS BUNDLE CARE')]
    for i,(mid,label) in enumerate(featured):
        row=rows[mid];x=40+i*182;c.setFillColor(PALE);c.rect(x,522,168,103,fill=1,stroke=0)
        paragraph(c,label,x+12,611,144,7.7,TEAL,True)
        paragraph(c,fmt(row['hospital_value'])+'%',x+12,589,144,30,NAVY,True)
        delta=row['gap_to_us'];paragraph(c,f"{'+' if delta>0 else ''}{fmt(delta)} pp vs CMS US {fmt(row['official_us'])}%",x+12,543,144,8.2,GRAY)
    paragraph(c,'THE FINDING',40,498,532,9,TEAL,True)
    paragraph(c,'Rideout’s readmission rate is descriptively above the national reference, while adjusted patient-experience top-box results are below it. Sepsis bundle performance supplies favorable context. These results support targeted questions; they do not identify causes or establish statistical significance.',40,478,532,10,GRAY,max_height=62)
    grid=[['Selected measure','Rideout','CMS US','Gap (pp)']]
    for mid,label in [('H_COMP_1_A_P','Nurse communication (adjusted)'),('H_HSP_RATING_9_10','Hospital rating 9-10 (adjusted)'),('H_RECMND_DY','Definitely recommend (adjusted)')]:
        row=rows[mid];grid.append([label,fmt(row['hospital_value'])+'%',fmt(row['official_us'])+'%',fmt(row['gap_to_us'])])
    grid=[[cell.replace('–','-') for cell in row] for row in grid]
    t=Table(grid,colWidths=[292,80,80,80]);t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTNAME',(0,1),(-1,-1),'Helvetica'),('FONTSIZE',(0,0),(-1,-1),9),('TEXTCOLOR',(0,0),(-1,-1),NAVY),('BACKGROUND',(0,0),(-1,0),PALE),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#d7e2e6')),('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9)]));_,height=t.wrap(532,200);t.drawOn(c,40,401-height)
    paragraph(c,'PROPOSED NEXT REVIEW',40,266,255,9,TEAL,True)
    paragraph(c,'1. Confirm definitions, source footnotes and eligible populations.<br/>2. Review authorized local transition and patient-feedback evidence.<br/>3. Propose a small PDSA test with process, outcome and balancing measures.',40,246,255,9.2,GRAY,max_height=110)
    paragraph(c,'WHAT THE DATA CANNOT TELL US',325,266,247,9,TEAL,True)
    paragraph(c,'No causal explanation or clinical effect is established. The four facilities are purposively selected, not case-mix matched. Directory ownership/emergency discrepancies are documented. A single snapshot cannot demonstrate improvement.',325,246,247,9.2,GRAY,max_height=110)
    c.setStrokeColor(colors.HexColor('#d7e2e6'));c.line(40,127,572,127)
    paragraph(c,'PERIODS & SOURCES',40,113,532,8,TEAL,True)
    paragraph(c,'HF readmissions: July 2023–June 2025. HCAHPS and sepsis: January–December 2025. HCAHPS percentages retain CMS survey-mode/patient-mix adjustment. CMS datasets: 632h-zaca / cvcs-xecj; dgck-syfz / 99ue-w85f; yv7e-xc69 / isrn-hqyy. <a href="https://data.cms.gov/provider-data/topics/hospitals" color="#087478">CMS Provider Data Catalog</a>. Reproduction and exact source rows: accompanying analytical report and evidence tables.'.replace('–','-'),40,97,532,8.1,GRAY,max_height=58)
    paragraph(c,'Independent open-source analysis • No affiliation or endorsement • No private patient data'.replace('•','|'),40,32,532,7.7,GRAY)
    c.save();assert len(PdfReader(out/'executive-brief.pdf').pages)==1


def detailed(evidence,out):
    s=styles();s['BodyCM'].fontSize=9.2;s['BodyCM'].leading=13.5
    story=[]
    def p(text):story.append(Paragraph(text,s['BodyCM']))
    def h(text):story.append(Paragraph(text,s['HeadingCM']))
    story.extend([Paragraph('California hospital quality review',s['TitleCM']),Paragraph('Independent analytical investigation | December 13, 2026',s['HeadingCM'])])
    p('Question: Which exact-period published results warrant further investigation at Adventist Health and Rideout, and what can a transparent comparison with selected California facilities establish? This analysis uses CMS facility aggregates; all stakeholder roles and proposed improvement activities are simulated.')
    h('Facility selection and comparability')
    p('Rideout is the focal facility. Sonora provides a second verified Adventist facility; Enloe Health and Kaiser Roseville provide nearby-region California context with available values for all five selected measures. Selection is purposive and transparent, not representative of a health system or a clinically matched cohort. No additional facility was added for branding.')
    story.append(table(['Facility / CCN','Rationale','Important limit'],[['Rideout / 050133','Focal Marysville facility','Ownership field has an unresolved source conflict'],['Sonora / 050335','Second verified Adventist facility','Emergency-services field has an unresolved source conflict'],['Enloe / 050039','Butte County regional context','Population and referral patterns are not matched'],['Kaiser Roseville / 050772','Placer County regional context','Delivery-system and enrolled populations may differ']],[150,180,198],s))
    h('Comparison contract')
    p('Every comparison joins exact measure identifier and observation period. Official CMS national/state references retain their source construction. The California facility mean gives equal weight to numeric facility values, includes the selected hospital and excludes nulls. It is not an official state rate or a pooled patient outcome. No statistical significance test, causal estimate or local risk-adjustment model is applied.')
    h('Executive interpretation')
    p('Rideout reports 22.0% for heart-failure readmissions versus 21.3% nationally; adjusted overall rating is 57% versus 72%. These descriptive differences motivate investigation. Sepsis process reporting is 86% versus 66%, illustrating why unrelated measures should not become a locally invented overall score.')
    story.append(PageBreak());story.append(Paragraph('Extraction, validation and lineage',s['TitleCM']))
    p('The acquisition workflow stores original CMS CSV bytes by SHA-256 and retains the release date, retrieval timestamp, schema, row count and source URL. Preflight checks every configured input on every load, including already-ingested snapshots. Explicit adapters retain CCN text, units, source periods and non-reporting states. Accepted facts and exceptions are loaded atomically.')
    c=evidence['counts'];p(f"The snapshot contains {c['source_rows']:,} raw rows across {c['datasets']} distributions, {c['facts']:,} accepted measure rows, {c['analyzed_facilities']:,} analyzed facilities, {c['measures']} measures and {c['benchmarks']:,} official references. The directory has {c['directory_facilities']:,} facilities; it is not the analyzed-facility denominator.")
    h('Executed validation')
    p(f"All accepted original fact rows and official reference rows were reconciled against checksummed CSVs. {c['null_facts']:,} expected unavailable/suppressed values remain null. {c['quarantined']} error rows refer to {c['unmatched_ccns']} CCNs absent from the loaded directory and are excluded. Negative tests exercise tampering, missing adapter columns, duplicate facts, invalid ranges, dates and identifier failures.")
    h('SQL and dimensional model')
    p('The clinical grain is facility x measure x reporting period x source snapshot. Current views select the latest acquired dataset snapshot; historical source rows remain immutable. Reproduce the case with case-study/reproduce.sql and scripts/build_case_study.py. The evidence CSV preserves values, periods and peer denominators; facility-performance.csv adds source row/snapshot keys.')
    h('Meaning of uncertainty')
    p('Published lower/higher estimates and source comparison categories are retained where supplied. CareMetrics does not infer an interval type, reconstruct risk-adjusted event counts, or compute binomial confidence intervals from adjusted HCAHPS percentages. Small cohorts and missingness limit interpretation. Descriptive differences should be reviewed with their original specification and source context.')
    h('Directory review')
    p('Rideout’s CMS ownership field conflicts with the hospital’s not-for-profit description; Sonora’s emergency-services flag conflicts with its official service page. Original values remain unchanged. The public cohort tool excludes flagged attributes when the corresponding filter is active. These two manual profile findings are separate from clinical fact quarantine. See docs/methods/directory-reconciliation.md for citations and handling.')
    for mid,interpretation in FINDINGS.items():
        story.append(PageBreak());story.append(Paragraph(interpretation['title'],s['TitleCM']))
        rows=[r for r in evidence['evidence'] if r['measure_id']==mid];focal=rows[0]
        p(f"Period: {focal['period_id'].replace('_',' to ')}. Unit: %. {'Lower' if focal['direction']=='lower' else 'Higher'} is favorable."+(' Values are CMS-published adjusted HCAHPS top-box percentages.' if mid.startswith('H_') else ''))
        path=str(out/(mid+'.png'));width,height=ImageReader(path).getSize()
        chart=Image(path,width=500,height=500*height/width)
        story.append(chart)
        story.append(table(['Facility','Published %','Gap vs CMS US (pp)'],[[r['hospital'],fmt(r['hospital_value']),fmt(r['gap_to_us'])] for r in rows],[288,105,135],s))
        p(f"CMS US: {fmt(focal['official_us'])}%. Official CMS CA: {fmt(focal['official_ca'])}. Independent CA facility mean: {focal['ca_facility_mean']:.2f}% (numeric n={focal['ca_numeric_facilities']}).")
        items=[('What it shows',f"Rideout: {fmt(focal['hospital_value'])}%; descriptive gap {fmt(focal['gap_to_us'])} percentage points to the official national reference."),('Does not establish',interpretation['does_not_establish']),('Why it matters',interpretation['matters']),('Additional evidence',interpretation['additional']),('Potential reviewers',interpretation['stakeholders']),('Monitoring proposal',interpretation['monitor'])]
        compact=ParagraphStyle('compact',fontName='Helvetica',fontSize=8.4,leading=11.3,textColor=GRAY)
        cells=[[Paragraph('<b>'+a+'</b>',compact),Paragraph(b,compact)] for a,b in items]
        t=Table(cells,colWidths=[104,424]);t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#dce5e9'))]));story.append(t)
    story.append(PageBreak());story.append(Paragraph('Proposed quality improvement plan',s['TitleCM']))
    p('All activities below are hypothetical and conditional on authorized local review. No hospital stakeholder participated in requirements gathering; no intervention was commissioned, approved or implemented.')
    h('Current-state hypothesis and future-state process')
    p('Illustrative current state: public aggregate finding -> uncertain local explanation -> request for validated process evidence. Proposed future state: confirm source/eligibility -> agree an investigation charter -> collect authorized local process evidence -> choose a small change -> measure process, outcome and balancing effects -> decide whether to adapt, adopt or stop.')
    h('Potential contributing factors - not established root causes')
    story.append(table(['Hypothesis category','Evidence a local team would need'],[['People / communication','Patient-feedback themes, language access and handoff practices'],['Process / coordination','Follow-up routing, scheduling completion and escalation paths'],['Information systems','Documentation timing, missing fields and definition alignment'],['Environment / demand','Unit/service-line context, workload and representative time periods'],['Measurement','Survey response, eligible denominator, exclusions and source lag']],[170,358],s))
    h('Conditional SMART objective')
    p('Within 30 days of local authorization, a simulated quality lead would approve a measure dictionary and review a defined sample of 30 eligible transition records. If a documented follow-up gap is confirmed, a 90-day pilot could target a 10-percentage-point increase in a locally validated follow-up-completion process measure. The baseline, sampling, time window and target would require local agreement; no current value or success is asserted.')
    h('PDSA and evaluation')
    p('<b>Plan:</b> document the hypothesis, inclusion rules, owner, test unit and data access. <b>Do:</b> conduct one small, approved test and log deviations. <b>Study:</b> compare the defined process with its verified baseline and review uncertainty, missingness and balancing workload. <b>Act:</b> adapt, stop or expand only after local review.')
    p('Candidate measures: completion of the agreed follow-up process (process), eligible unplanned return visits under a locally specified definition (outcome), and staff time/contact burden or access inequity (balancing). These are proposed local measures, not calculated patient-level outcomes. CMS public readmission/HCAHPS windows may lag too far to evaluate a short pilot.')
    story.append(PageBreak());story.append(Paragraph('Data quality and limitations appendix',s['TitleCM']))
    story.append(table(['Evidence class','Treatment'],[['Expected null results',f"{c['null_facts']:,}; retained with raw value, status and footnote, never imputed to zero"],['Unmatched facility references',f"{c['quarantined']} rows / {c['unmatched_ccns']} CCNs; quarantined, not silently re-keyed"],['Manual directory conflicts','Two documented fields; no clinical fact override'],['Numeric case coverage','Rideout: 44 of 48 supported measure rows; analytic scope, not regulatory compliance'],['Longitudinal / SPC','No reviewed comparable series; change/SPC output disabled']],[170,358],s))
    h('Practical limits')
    p('The release is a cross-sectional public-data snapshot. Publication, retrieval, fiscal and observation dates differ. Measure-specific populations, risk adjustment, survey changes, suppression and reporting coverage restrict comparison. Directory similarity is not patient case-mix equivalence. The four-facility crosswalk is a reviewed subset, not an exhaustive health-system roster. CMS program points/ratios and adjusted clinical percentages are not interchangeable.')
    p('No internal clinical records, patient-level operational data, access to EHR systems, clinical validation, statistical superiority, payment penalty calculation or improvement effect is established. The separate operational and interoperability examples are explicitly synthetic and physically isolated.')
    story.append(PageBreak());story.append(Paragraph('Source references and reproduction',s['TitleCM']))
    for source in evidence['sources']:
        if source['id'] in ['xubh-q36u','632h-zaca','cvcs-xecj','dgck-syfz','99ue-w85f','84jm-wiui','yv7e-xc69','isrn-hqyy']:
            p(f"<b>{escape(source['title'])}</b> ({source['id']}). <a href=\"{source['landing_page']}\" color=\"#087478\">CMS source page</a>. Retrieved {source['retrieved_at'][:10]}. Exact URL/hash/row: provenance/manifest.json and case-study/facility-performance.csv.")
    p('Additional methods: CMS Hospital Data Dictionary; October 2026 HCAHPS mode/patient-mix adjustment; AHRQ quality-improvement toolkit. Full linked source catalog: RESEARCH.md. Reproduction: python -m scripts.build_case_study after ingestion and source reconciliation.');p(DISCLAIMER)
    SimpleDocTemplate(str(out/'analytical-report.pdf'),pagesize=(612,792),leftMargin=42,rightMargin=42,topMargin=42,bottomMargin=54,title='CareMetrics | California hospital quality analysis',author='Emily Mynhier').build(story,onFirstPage=footer,onLaterPages=footer)


def main():
    out=ROOT/'case-study';evidence=json.loads((out/'evidence.json').read_text())
    (out/'interpretation.json').write_text(json.dumps(FINDINGS,indent=2))
    brief(evidence,out);detailed(evidence,out)
    print('Clinical brief pages:',len(PdfReader(out/'executive-brief.pdf').pages),'Detailed report pages:',len(PdfReader(out/'analytical-report.pdf').pages))

if __name__=='__main__':main()
