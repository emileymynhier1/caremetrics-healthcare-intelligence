import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const root=new URL('../../',import.meta.url).pathname;
const e=JSON.parse(await fs.readFile(root+'case-study/evidence.json','utf8'));
const wb=Workbook.create(), navy='#14394D',teal='#087F83';
wb.worksheets.add('Executive summary');
function col(n){let s='';for(;n;n=Math.floor((n-1)/26))s=String.fromCharCode(65+(n-1)%26)+s;return s}
function sheet(name,title,headers,rows,widths){
 const sh=wb.worksheets.items.find(s=>s.name===name)||wb.worksheets.add(name),end=col(headers.length+1),last=rows.length+6;
 sh.showGridLines=false;sh.getRange(`A1:${end}${Math.max(last,40)}`).format.font={name:'Helvetica Neue',size:10,color:'#26485B'};
 sh.getRange('A:A').format.columnWidth=2.83203125;
 sh.getRange(`B2:${headers.length<7?end:'H'}2`).merge();sh.getRange('B2').values=[[title]];sh.getRange('B2').format.font={name:'Helvetica Neue',size:14,bold:true,color:navy};sh.getRange('B2').format.rowHeight=25;sh.getRange(`B2:${end}2`).format.borders={bottom:{style:'thin',color:'#A9BAC4'}};
 sh.getRange('B3').values=[[name]];sh.getRange('B3').format.font={name:'Helvetica Neue',size:10,color:'#637987'};
 sh.getRange(`B6:${end}${last}`).values=[headers,...rows];
 sh.getRange(`B6:${end}6`).format.fill='#E7EEF2';sh.getRange(`B6:${end}6`).format.font={name:'Helvetica Neue',size:10,bold:true,color:navy};sh.getRange(`B6:${end}6`).format.rowHeight=32;
 sh.getRange(`B6:${end}${last}`).format.verticalAlignment='center';sh.getRange(`B6:${end}${last}`).format.wrapText=true;
 sh.getRange(`B7:${end}${last}`).format.rowHeight=32;
 widths.forEach((w,i)=>sh.getRange(`${col(i+2)}:${col(i+2)}`).format.columnWidth=w);
 const t=sh.tables.add(`B6:${end}${last}`,true,name.replaceAll(' ',''));t.style='TableStyleLight1';t.showBandedRows=false;sh.freezePanes.freezeRows(6);
 return sh;
}
const performance=sheet('Hospital performance','Published CMS results | four verified facilities',
 ['CCN','Hospital','Measure ID','Category','Period','Value','Unit','Status','Direction','Raw source text','Footnotes','Snapshot SHA-256','Source row'],
 e.facts.map(r=>[r.ccn,r.hospital_name,r.measure_id,r.category,r.period_label,r.value,r.unit,r.value_status,r.direction,r.raw_value,r.footnote_text,r.snapshot_id,r.source_row]),[12,40,25,23,35,12,10,17,12,22,45,28,12]);
 performance.getRange('B7:B198').setNumberFormat('@');performance.getRange('G7:G198').setNumberFormat('0.000;-0.000;0.000');
 const bench=sheet('Benchmark calculations','Exact-period benchmark comparisons | gaps in percentage points',
 ['Hospital','Measure ID','Period','Value (%)','CMS US (%)','CMS CA (%)','CA facility mean (%)','CA numeric n','Direction','Gap to US (pp)','Relative gap to US','Unfavorable gap?'],
 e.evidence.map(r=>[r.hospital,r.measure_id,r.period_id,null,r.official_us,r.official_ca,r.ca_facility_mean,r.ca_numeric_facilities,r.direction,null,null,null]),[25,26,35,13,14,14,19,14,12,17,19,18]);
 e.evidence.forEach((r,i)=>{let row=i+7,raw=e.facts.findIndex(f=>f.ccn===r.ccn&&f.measure_id===r.measure_id&&f.period_id===r.period_id)+7;
 bench.getRange(`E${row}`).formulas=[[`=IF(COUNT('Hospital performance'!G${raw})=0,"",'Hospital performance'!G${raw})`]];
 bench.getRange(`K${row}:M${row}`).formulas=[[`=IF(COUNT(E${row}:F${row})<2,"",E${row}-F${row})`,`=IF(COUNT(E${row}:F${row})<2,"n.a.",IFERROR(K${row}/ABS(F${row}),"n.a."))`,`=IF(COUNT(K${row})=0,"Not available",IF(J${row}="lower",IF(K${row}>0,"Review","At/favorable"),IF(K${row}<0,"Review","At/favorable")))`]];
 });
 bench.getRange('E7:H26').setNumberFormat('0.00');bench.getRange('K7:K26').setNumberFormat('+0.00;-0.00;0.00');bench.getRange('L7:L26').setNumberFormat('0.0%');
 bench.getRange('M7:M26').conditionalFormats.add('containsText',{text:'Review',format:{fill:'#FFF0DB',font:{color:'#8A5A15'}}});
 const summary=sheet('Executive summary','CareMetrics | independent public hospital quality analysis',
 ['Hospital','HF readmissions (%)','CMS US (%)','Gap (pp)','Rating 9–10 (%)','CMS US (%)','Gap (pp)'],
 e.coverage.map(r=>[r.hospital,null,null,null,null,null,null]),[28,23,16,15,23,16,15]);
 e.coverage.forEach((r,i)=>{let row=i+7,a=e.evidence.findIndex(x=>x.ccn===r.ccn&&x.measure_id==='READM_30_HF')+7,b=e.evidence.findIndex(x=>x.ccn===r.ccn&&x.measure_id==='H_HSP_RATING_9_10')+7;
 summary.getRange(`C${row}:H${row}`).formulas=[[`='Benchmark calculations'!E${a}`,`='Benchmark calculations'!F${a}`,`='Benchmark calculations'!K${a}`,`='Benchmark calculations'!E${b}`,`='Benchmark calculations'!F${b}`,`='Benchmark calculations'!K${b}`]];
 });summary.getRange('C7:H10').setNumberFormat('0.0');
 const notes=[['Question','Which published gaps warrant follow-up at the two selected Adventist facilities?'],['Reading the numbers','HF readmissions: July 2023–June 2025. HCAHPS: calendar 2025, adjusted for survey mode and patient mix.'],['Comparability','Official CMS US and CA references differ from our unweighted mean of available California facility scores. Do not pool measures or periods.'],['Decision use','Descriptive gaps are investigation signals, not proof of cause, clinical significance or avoidable events.'],['Missing values','Blank numeric cells preserve missing/suppressed source values. Genuine zero remains numeric zero.'],['Scope','Four purposively selected facilities, not a matched cohort or full system roster. See directory-reconciliation.md for two profile conflicts.'],['Attribution','CMS Provider Data Catalog, public hospital aggregate files; retrieved December 12, 2026 Pacific. See Sources.'],['Independence','Independent initiative by Emily Mynhier, developed with AI assistance. Not affiliated with or endorsed by Adventist Health.']];
 summary.getRange('B13:C20').values=notes;summary.getRange('B13:B20').format.font={name:'Helvetica Neue',size:10,bold:true,color:navy};
 for(let i=13;i<=20;i++){summary.getRange(`C${i}:H${i}`).merge();summary.getRange(`B${i}:H${i}`).format.wrapText=true;summary.getRange(`B${i}:H${i}`).format.rowHeight=36;}
 function chart(sh,ranges,title,tl,br){const c=sh.charts.add('bar',ranges);c.title=title;c.setPosition(tl,br);c.hasLegend=false;c.titleTextStyle.fontSize=14;c.titleTextStyle.typeface='Helvetica Neue';c.xAxis={axisType:'textAxis',textStyle:{fontSize:10,typeface:'Helvetica Neue'},majorGridlines:null,minorGridlines:null};c.yAxis={min:0,numberFormatCode:'0',textStyle:{fontSize:10,typeface:'Helvetica Neue'}};c.series.items[0].fill=teal;return c;}
 chart(summary,[summary.getRange('B6:B10'),summary.getRange('C6:C10')],'Heart failure readmissions (%) | lower is favorable','B23','E39');
 chart(summary,[summary.getRange('B6:B10'),summary.getRange('F6:F10')],'Overall rating 9–10 (%) | higher is favorable','F23','I39');
 const dq=sheet('Data quality','Validation results | source meaning preserved', ['Rule','Severity','Findings','Interpretation'],e.quality.map(r=>[r.rule,r.severity,r.count,r.severity==='error'?'Quarantined; 38 CCNs absent from current directory. No auto-link by name.':'Unavailable or suppressed values retained as typed nulls, not zero.']),[25,16,17,85]);
 dq.getRange('B12:E17').values=[['Scope','Value','Basis','Meaning'],['Source distributions',e.counts.datasets,'Manifest','Nine hospital measure/directory families plus benchmarks and metadata'],['Source rows',e.counts.source_rows,'All 21 CSVs','Includes unsupported measures retained in raw'],['Accepted hospital facts',e.counts.facts,'Validated layer','48 supported measures, 4,787 distinct analyzed facilities'],['Expected null facts',e.counts.null_facts,'Validated layer','Missing values are not a pipeline failure'],['Quarantined',e.counts.quarantined,'Validation layer','Excluded from all analytical calculations']];dq.getRange('B12:E17').format.wrapText=true;dq.getRange('B12:E17').format.rowHeight=42;
 dq.getRange('D7:D8').setNumberFormat('#,##0');dq.getRange('C13:C17').setNumberFormat('#,##0');
 sheet('Data dictionary','Supported measures and official definition references',['Measure ID','Measure name','Category','Unit','Direction','Definition','Methodology URL'],e.measures.map(r=>[r.measure_id,r.name,r.category,r.unit,r.direction,r.definition,r.methodology_url]),[26,60,24,12,13,90,55]);
 sheet('Sources','Immutable source snapshots | public CMS distributions',['Dataset ID','Title','Released','Retrieved UTC','Source rows','SHA-256','CMS page','CSV URL'],e.sources.map(r=>[r.id,r.title,r.released,r.retrieved_at.slice(0,19).replace('T',' ')+' UTC',r.rows,r.sha256,r.landing_page,r.url]),[16,65,17,29,18,75,55,75]);
 const reviewRows=e.evidence.filter(r=>r.ccn==='050133');
 const review=sheet('Review register','Local review register for Rideout findings',
 ['Measure ID','Gap to US (pp)','Review status','Reviewer role','Follow-up question or decision','Record readiness'],
 reviewRows.map(r=>[r.measure_id,null,'Not started',null,null,null]),[27,20,23,27,78,27]);
 review.getRange('D7:D11').dataValidation={rule:{type:'list',values:['Not started','In review','Reviewed']}};
 review.getRange('D7:F11').format.fill='#FFF5D9';
 review.getRange('C7:C11').setNumberFormat('+0.0;-0.0;0.0');
 reviewRows.forEach((r,i)=>{const row=i+7,source=e.evidence.findIndex(x=>x.ccn===r.ccn&&x.measure_id===r.measure_id)+7;
   review.getRange(`C${row}`).formulas=[[`='Benchmark calculations'!K${source}`]];
   review.getRange(`G${row}`).formulas=[[`=IF(D${row}<>"Reviewed","Open",IF(OR(E${row}="",F${row}=""),"Add reviewer and note","Review recorded"))`]];
 });
 review.getRange('G7:G11').conditionalFormats.add('containsText',{text:'Add reviewer',format:{fill:'#FFF0DB',font:{color:'#8A5A15'}}});
 review.getRange('B14:F14').merge();review.getRange('B14').values=[['Enter a reviewer role and follow-up note before marking a row Reviewed. This local register does not change CMS source data.']];review.getRange('B14:F14').format.wrapText=true;review.getRange('B14:F14').format.rowHeight=30;
 review.getRange('B16:C18').values=[['Open records',null],['Complete review records',null],['Incomplete reviewed records',null]];
 review.getRange('C16:C18').formulas=[['=COUNTIF(G7:G11,"Open")'],['=COUNTIF(G7:G11,"Review recorded")'],['=COUNTIF(G7:G11,"Add reviewer and note")']];
 review.getRange('B16:C18').format.rowHeight=14;
 // A reviewed status alone must not claim a complete review.
 review.getRange('D7').values=[['Reviewed']];wb.recalculate();if(review.getRange('G7').values[0][0]!=='Add reviewer and note')throw new Error('Missing review inputs incorrectly accepted');
 review.getRange('E7:F7').values=[['Simulated quality lead','Confirm eligible population before interpretation.']];wb.recalculate();if(review.getRange('G7').values[0][0]!=='Review recorded')throw new Error('Completed review not recognized');
 review.getRange('D7:F7').values=[['Not started',null,null]];
 wb.recalculate();
 const check=await wb.inspect({kind:'table',range:'Executive summary!B6:H10',include:'values,formulas',tableMaxRows:8,tableMaxCols:8});console.log(JSON.stringify(check));
 // Perturb a real input to verify dependency recalculation and zero/null semantics.
 const raw=e.facts.findIndex(r=>r.ccn==='050133'&&r.measure_id==='READM_30_HF')+7,cell=performance.getRange(`G${raw}`),old=cell.values;cell.values=[[0]];wb.recalculate();console.log('Zero input:',JSON.stringify(bench.getRange('E7:M7').values));cell.values=[[null]];wb.recalculate();console.log('Null input:',JSON.stringify(bench.getRange('E7:M7').values));cell.values=old;wb.recalculate();
 wb.worksheets.items.find(s=>s.name==='Data dictionary').getRange('B7:H54').format.rowHeight=66;
 wb.worksheets.items.find(s=>s.name==='Sources').getRange('B7:I27').format.rowHeight=52;
 await fs.mkdir(new URL('../../work/artifacts/workbook-previews',import.meta.url),{recursive:true});
 for(const sh of wb.worksheets.items){let end=sh.name==='Executive summary'?'I39':sh.name==='Benchmark calculations'?'M15':sh.name==='Hospital performance'?'J14':sh.name==='Data quality'?'E17':sh.name==='Data dictionary'?'H12':sh.name==='Review register'?'G18':'I12';const png=await wb.render({sheetName:sh.name,range:`B2:${end}`,scale:1,format:'png'});await fs.writeFile(new URL('../../work/artifacts/workbook-previews/'+sh.name.replaceAll(' ','-')+'.png',import.meta.url),new Uint8Array(await png.arrayBuffer()));}
 await (await SpreadsheetFile.exportXlsx(wb)).save(root+'bi/caremetrics-analysis.xlsx');
 console.log('Workbook exported');
