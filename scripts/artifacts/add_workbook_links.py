"""Add native URL relationships while preserving table/drawing relationships."""
import json,zipfile,xml.etree.ElementTree as E
from pathlib import Path
import sys
p=Path(sys.argv[1]);data=json.load(open(p/'case-study/evidence.json'));book=p/'bi/caremetrics-analysis.xlsx'
ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main';rel='http://schemas.openxmlformats.org/officeDocument/2006/relationships';pkg='http://schemas.openxmlformats.org/package/2006/relationships'
E.register_namespace('',ns);E.register_namespace('r',rel)
with zipfile.ZipFile(book) as z:files={n:z.read(n) for n in z.namelist()}
links={5:[('H'+str(i+7),r['methodology_url']) for i,r in enumerate(data['measures'])],6:[(col+str(i+7),r[key]) for i,r in enumerate(data['sources']) for col,key in [('H','landing_page'),('I','url')]]}
for n,pairs in links.items():
    xml=E.fromstring(files[f'xl/worksheets/sheet{n}.xml']);h=E.Element('{'+ns+'}hyperlinks');rp=f'xl/worksheets/_rels/sheet{n}.xml.rels'
    rels=E.fromstring(files[rp]) if rp in files else E.Element('{'+pkg+'}Relationships')
    for i,(cell,url) in enumerate(pairs,1):
        E.SubElement(h,'{'+ns+'}hyperlink',{'ref':cell,'{'+rel+'}id':f'rIdLink{i}'})
        E.SubElement(rels,'{'+pkg+'}Relationship',{'Id':f'rIdLink{i}','Type':rel+'/hyperlink','Target':url,'TargetMode':'External'})
    children=list(xml);after={'printOptions','pageMargins','pageSetup','headerFooter','drawing','legacyDrawing','tableParts','extLst'}
    idx=next((i for i,c in enumerate(children) if c.tag.split('}')[-1] in after),len(children));xml.insert(idx,h)
    files[f'xl/worksheets/sheet{n}.xml']=E.tostring(xml,encoding='utf-8',xml_declaration=True);files[rp]=E.tostring(rels,encoding='utf-8',xml_declaration=True)
with zipfile.ZipFile(book,'w',zipfile.ZIP_DEFLATED) as z:
    for n,b in files.items():z.writestr(n,b)
