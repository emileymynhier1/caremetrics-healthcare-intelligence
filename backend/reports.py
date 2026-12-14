"""Reproducible PDF and tabular reporting from the same analytics layer as the API."""
import csv,io,json,re
from datetime import datetime,timezone
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,KeepTogether
from reportlab.graphics.shapes import Drawing,Rect,String,Line
from backend.analytics import rows,performance,comparison
DISCLAIMER='Independent analysis of publicly available CMS data. Not affiliated with or endorsed by Adventist Health or CMS. Proposed follow-up actions are analytical hypotheses, not clinical recommendations.'
NAVY=colors.HexColor('#102d43');TEAL=colors.HexColor('#087e83');GRAY=colors.HexColor('#526575')
def text(s):return escape(str(s if s is not None else 'Not available'))
def fmt(v):return 'Not available' if v is None else f'{v:,.2f}'.rstrip('0').rstrip('.')
def styles():
    s=getSampleStyleSheet();s.add(ParagraphStyle(name='TitleCM',fontName='Helvetica-Bold',fontSize=25,leading=29,textColor=NAVY,spaceAfter=18));s.add(ParagraphStyle(name='HeadingCM',fontName='Helvetica-Bold',fontSize=13,leading=17,textColor=NAVY,spaceBefore=14,spaceAfter=7,keepWithNext=True));s.add(ParagraphStyle(name='BodyCM',fontName='Helvetica',fontSize=10,leading=15,textColor=GRAY,spaceAfter=8));s.add(ParagraphStyle(name='SmallCM',fontName='Helvetica',fontSize=8,leading=11,textColor=GRAY));return s

def table(headers,data,widths,s):
    grid=[[Paragraph(text(x),s['SmallCM']) for x in headers]]+[[Paragraph(text(x),s['SmallCM']) for x in r] for r in data]
    t=Table(grid,colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5f2f1')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#d9e3e8'))]));return t

def footer(canvas,doc):
    canvas.setStrokeColor(TEAL);canvas.line(42,42,570,42);canvas.setFont('Helvetica',8);canvas.setFillColor(GRAY);canvas.drawString(42,29,'CareMetrics | Emily Mynhier | Independent open-source project');canvas.drawRightString(570,29,str(doc.page))
def chart(values,labels,title):
    d=Drawing(520,160);d.add(String(0,145,title,fontName='Helvetica-Bold',fontSize=10,fillColor=NAVY));finite=[v for v in values if v is not None];maximum=max(finite+[1])*1.1
    for i,(label,val) in enumerate(zip(labels,values)):
        y=111-i*30;d.add(String(0,y,label[:24],fontSize=9,fillColor=GRAY))
        if val is not None:
            w=max(0,val)/maximum*300;d.add(Rect(145,y-3,w,14,fillColor=TEAL if i==0 else colors.HexColor('#a6b9c4'),strokeColor=None));d.add(String(151+w,y,fmt(val),fontSize=9,fillColor=NAVY))
        else:d.add(String(145,y,'Not available',fontSize=9,fillColor=GRAY))
    return d

def pdf_report(kind,ccn,*,public_sample=False):
    s=styles();buf=io.BytesIO();doc=SimpleDocTemplate(buf,pagesize=(612,792),rightMargin=42,leftMargin=42,topMargin=45,bottomMargin=56)
    hospitals=rows('SELECT * FROM current_hospital WHERE ccn=:c',{'c':ccn});h=hospitals[0] if hospitals else {'name':'No matching facility','ccn':ccn}
    data=performance(ccn=ccn)['rows'];titles={'executive':'Executive quality review','benchmark':'Hospital benchmarking','experience':'Patient experience review','quality':'Data quality assessment','initiative':'Quality improvement review'}
    scope='All ingested facilities | Dataset-wide validation' if kind=='quality' else text(h['name'])+' | CCN '+text(ccn)
    story=[Paragraph('CareMetrics / PERFORMANCE INTELLIGENCE',s['SmallCM']),Spacer(1,10),Paragraph(titles[kind],s['TitleCM']),Paragraph(scope,s['HeadingCM']),Paragraph('Generated '+datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),s['SmallCM'])]
    def heading(v):story.append(Paragraph(v,s['HeadingCM']))
    def para(v):story.append(Paragraph(v,s['BodyCM']))
    heading('Executive summary')
    if kind=='quality':
        counts=rows('SELECT rule,severity,COUNT(*) n FROM fact_data_quality GROUP BY rule,severity ORDER BY severity,rule')
        para('This review separates expected CMS non-reporting from validation failures. Suppression and unavailable values remain null. Error-level rows are quarantined and excluded from analytics; acknowledging an issue does not alter source data.')
        story.append(table(['Rule','Severity','Findings'],[[r['rule'],r['severity'],r['n']] for r in counts],[280,100,148],s))
        heading('Investigation queue')
        q=rows('SELECT ccn,measure_id,rule,source_row FROM fact_data_quality WHERE severity=\'error\' ORDER BY id LIMIT 8')
        story.append(table(['CCN','Measure','Rule','CSV row'],[[r[k] for k in ['ccn','measure_id','rule','source_row']] for r in q],[70,180,180,98],s))
        para('Use the governance record viewer to inspect the original payload, source hash and resolution status. Facility reference mismatches require identity reconciliation before inclusion; do not infer that the hospital reported incorrect clinical data.')
    elif kind=='initiative':
        ini=[] if public_sample else rows('SELECT * FROM quality_initiative WHERE ccn=:c ORDER BY created_at',{'c':ccn})
        para(f'{len(ini)} locally recorded demonstration initiatives for this facility. Targets are proposed; no patient outcome improvement or intervention effect is established.')
        for x in ini:
            heading(text(x['title']));para(f"Measure {text(x['measure_id'])}; baseline {fmt(x['baseline'])}; target {fmt(x['target'])}; role {text(x['owner_role'])}; status {text(x['status'])}.");para(text(x['hypothesis']))
            for a in json.loads(x['actions_json']):para('Action: '+text(a['text'])+' | Due '+text(a.get('due_date'))+' | '+('Done' if a['done'] else 'Open'))
            for cycle in json.loads(x['cycles_json']):
                for phase in ['plan','do','study','act']:para(phase.title()+': '+text(cycle[phase] or 'Not recorded'))
        if not ini:para('Create an initiative from a numeric published baseline in the workbench. Record a hypothesis, demonstration owner, actions and a PDSA cycle before using this report for a committee discussion.')
    else:
        selected=[r for r in data if kind!='experience' or r['category']=='Patient experience']
        numeric=sum(r['value'] is not None for r in selected)
        para(f'{numeric} of {len(selected)} supported facility measure rows have numeric results. Coverage describes the configured analytic measure set, not CMS reporting compliance. Each comparison below uses the same measure and exact reporting period.')
        featured=next((r for r in selected if r['measure_id']==('H_HSP_RATING_9_10' if kind=='experience' else 'READM_30_HF')),selected[0] if selected else None)
        if featured:
            cmp=comparison(featured['measure_id'],featured['period_id']);nat=next((r['value'] for r in cmp['official'] if r['geography']=='US'),None)
            heading(text(featured['measure_name']));story.append(chart([featured['value'],cmp['statistics']['mean'],nat],['Selected hospital','CA facility mean','Official CMS national'],f"{featured['unit']} | {featured['period_label']}"));para(f"CA mean includes {cmp['statistics']['n']} numeric facilities and is independently calculated without volume weights. It is not an official state rate. Lower is favorable." if featured['direction']=='lower' else f"CA mean includes {cmp['statistics']['n']} numeric facilities and is independently calculated without volume weights. Higher is favorable.")
        heading('Measure findings')
        references=rows("""
            SELECT b.measure_id,b.period_id,b.value
            FROM fact_benchmark b JOIN source_snapshot s ON b.snapshot_id=s.snapshot_id
            WHERE b.geography='US' AND s.retrieved_at=(
                SELECT MAX(v.retrieved_at) FROM source_snapshot v WHERE v.dataset_id=s.dataset_id
            )""")
        national={(r['measure_id'],r['period_id']):r['value'] for r in references}
        report_rows=[]
        for r in selected:
            ref=national.get((r['measure_id'],r['period_id']))
            hospital_value=fmt(r['value'])+(' '+r['unit'] if r['value'] is not None else '')
            report_rows.append([r['measure_name']+' ('+r['measure_id']+')',hospital_value,fmt(ref),r['period_label']])
        story.append(table(['CMS measure','Hospital','CMS US','Reporting period'],report_rows,[208,75,65,180],s))
        heading('Definitions and source qualifications')
        para('Measure titles use CMS published names. Percentages are source-reported rates or response percentages. SIR and ERR are ratios, not percentages. Program scores apply to fiscal years with differing component observation periods. No patient-level rates or risk adjustments are recomputed.')
        notes=[r for r in selected if r['footnote_text']]
        for r in notes:para(text(r['measure_id'])+': '+text(r['footnote_text']))
    heading('Methodology and limitations')
    if kind=='initiative':
        para('Baselines are published CMS aggregates. Targets, actions and PDSA entries are locally recorded proposals, not evidence of implementation. Compare later observations only when measure definitions and reporting windows are comparable. No causal effect, trend or SPC result is established.')
    else:
        para('Absolute gap = facility value minus reference. Relative gap = absolute gap / absolute reference x 100; undefined when the reference is zero. Compare exact measure identifiers and reporting windows. Missing results are excluded from descriptive means. Differences are descriptive and do not establish statistical significance. Public measures may lag operations and apply to different populations. There is no comparable longitudinal series in the initial release; no trend or SPC result is asserted.')
    heading('Proposed follow-up')
    para('Confirm the source baseline with a quality lead. Review the hypothesis, assign an owner and record a prospective evaluation plan before proposing a PDSA test.' if kind=='initiative' else 'Confirm measure eligibility, definitions and source footnotes with a quality lead. Review reporting completeness and comparable peers. Investigate local process information before proposing a small PDSA test. Record the rationale and a prospective evaluation plan; do not infer causes from a public benchmark gap.')
    heading('Sources')
    para('Centers for Medicare &amp; Medicaid Services, Provider Data Catalog: https://data.cms.gov/provider-data/topics/hospitals. Exact distribution URLs, checksums and retrieval times are available in the application lineage viewer and dataset manifests. CMS Hospital Data Dictionary (October 2026): https://data.cms.gov/provider-data/sites/default/files/data_dictionaries/hospital/HOSPITAL_Data_Dictionary.pdf')
    para(DISCLAIMER);doc.build(story,onFirstPage=footer,onLaterPages=footer);return buf.getvalue()

def safe_csv(value):
    if isinstance(value,str) and re.match(r'^[\t\r\n]|^[\s\ufeff]*[=+@＝＋＠－-]',value):return "'"+value
    return value

def export_data(format,ccn=None,state='CA',measure_id=None):
    data=[]
    while True:
        page=performance(ccn=ccn,state=state,measure_id=measure_id,limit=10000,offset=len(data))
        data.extend(page['rows'])
        if len(data)>=page['total']:break
        if not page['rows']:raise RuntimeError('Export pagination ended before all selected rows were read')
    keys=['ccn','hospital_name','state','system','measure_id','measure_name','category','period_id','start_date','end_date','value','raw_value','value_status','unit','direction','footnote','footnote_text','snapshot_id','source_row']
    if format=='csv':
        s=io.StringIO(newline='');w=csv.writer(s);w.writerow(keys)
        for r in data:w.writerow([safe_csv(r.get(k)) for k in keys])
        return s.getvalue().encode('utf-8-sig'),'text/csv'
    # Runtime application export; the analytical workbook is separately authored and verified.
    from openpyxl import Workbook
    from openpyxl.styles import Font,PatternFill
    wb=Workbook();ws=wb.active;ws.title='Hospital performance';ws.append(keys)
    for r in data:ws.append([safe_csv(r.get(k)) for k in keys])
    for c in ws[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='102D43')
    ws.freeze_panes='C2';ws.auto_filter.ref=ws.dimensions
    from openpyxl.utils import get_column_letter
    for i,k in enumerate(keys,1):ws.column_dimensions[get_column_letter(i)].width=24 if k!='measure_name' else 60
    note=wb.create_sheet('Read me');note.append(['Source','CMS Provider Data Catalog']);note.append(['URL','https://data.cms.gov/provider-data/topics/hospitals']);note.append(['Missing values','Blank numeric values retain raw_value and value_status; never zero imputed.']);note.append(['Disclosure',DISCLAIMER]);note.column_dimensions['A'].width=25;note.column_dimensions['B'].width=110
    b=io.BytesIO();wb.save(b);return b.getvalue(),'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
