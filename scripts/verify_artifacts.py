"""Read exported office artifacts and reconcile saved values to case evidence."""
import hashlib,json,re,zipfile,xml.etree.ElementTree as ET
from openpyxl import load_workbook
from pypdf import PdfReader
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.db import ROOT


def main():
    evidence=json.loads((ROOT/'case-study/evidence.json').read_text())
    path=ROOT/'bi/caremetrics-analysis.xlsx';formulas=load_workbook(path,data_only=False);cached=load_workbook(path,data_only=True)
    assert len(formulas.sheetnames)==7
    for i,source in enumerate(evidence['facts'],7):
        sheet=cached['Hospital performance']
        assert sheet[f'B{i}'].value==source['ccn']
        assert sheet[f'D{i}'].value==source['measure_id']
        assert sheet[f'G{i}'].value==source['value']
        assert sheet[f'N{i}'].value==source['source_row']
    for i,source in enumerate(evidence['evidence'],7):
        sheet=cached['Benchmark calculations']
        assert sheet[f'E{i}'].value==source['hospital_value']
        assert abs(sheet[f'K{i}'].value-source['gap_to_us'])<1e-9
    assert cached['Executive summary']['C7'].value==22
    assert cached['Review register']['C16'].value==5
    assert cached['Review register']['C17'].value==0
    assert cached['Review register']['C18'].value==0
    errors=[];formula_count=0
    for sheet in formulas:
        for row in sheet:
            for cell in row:
                if cell.data_type=='f':formula_count+=1
                if cached[sheet.title][cell.coordinate].data_type=='e':errors.append((sheet.title,cell.coordinate))
    assert not errors
    validation=sum(len(s.data_validations.dataValidation) for s in formulas)
    assert validation>=1
    artifact_files=['case-study/executive-brief.pdf','case-study/analytical-report.pdf','case-study/caremetrics-case-study.pptx','bi/caremetrics-analysis.xlsx','operational-case/operational-report.pdf']
    ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
    with zipfile.ZipFile(ROOT/artifact_files[2]) as z:
        slides=[n for n in z.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml')]
        notes=[n for n in z.namelist() if n.startswith('ppt/notesSlides/notesSlide') and n.endswith('.xml')]
        assert len(slides)==len(notes)==10
        for name in notes:
            root=ET.fromstring(z.read(name));text=' '.join(x.text or '' for x in root.findall('.//a:t',ns))
            assert 'Notes' in text and 'Sources' in text
            assert root.find('.//a:buChar',ns) is not None
        native_charts=len([n for n in z.namelist() if re.search(r'/charts/chart\d+\.xml$',n)])
        assert native_charts==2
    pages={p:len(PdfReader(ROOT/p).pages) for p in artifact_files if p.endswith('.pdf')}
    assert pages['case-study/executive-brief.pdf']==1
    result={'workbook':{'sheets':len(formulas.sheetnames),'source_rows_reconciled':len(evidence['facts']),'benchmark_rows_reconciled':len(evidence['evidence']),'formulas':formula_count,'formula_errors':errors,'tables':sum(len(s.tables) for s in formulas),'charts':sum(len(s._charts) for s in formulas),'data_validation_rules':validation,'conditional_format_groups':sum(len(s.conditional_formatting) for s in formulas),'review_register_initial_open':5},'presentation':{'slides':len(slides),'slides_with_structured_notes':len(notes),'native_charts':native_charts},'pdf_pages':pages,'sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in artifact_files},'boundary':'Saved OOXML values/features and PDF pagination checked; separate rendered visual review performed. No Microsoft Excel or PowerPoint UI execution claimed.'}
    (ROOT/'reports/artifact-verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))


if __name__=='__main__':main()
