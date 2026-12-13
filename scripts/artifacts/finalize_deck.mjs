import fs from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {Workbook,SpreadsheetFile,FileBlob,PresentationFile} from '@oai/artifact-tool';
const dir=new URL('../../work/artifacts/deck/',import.meta.url).pathname,workspace=new URL('../../',import.meta.url).pathname,root=workspace;
execFileSync('python3',['-c',`from zipfile import ZipFile
from pathlib import Path
d=Path(${JSON.stringify(dir)})
with ZipFile(d/'candidate.pptx') as z:
 for n in z.namelist():
  if n.endswith('.xlsx'):(d/n.split('/')[-1]).write_bytes(z.read(n))
`]);
const sourceNotes=['CMS 632h-zaca and cvcs-xecj; case-study/benchmark-evidence.csv rows 2–5. READM_30_HF, July 2023–June 2025. Values in percent.','CMS dgck-syfz and 99ue-w85f; case-study/benchmark-evidence.csv rows 10–13. H_HSP_RATING_9_10, calendar 2025. Values in percent.'];
for(const [i,file] of ['package.xlsx','package2.xlsx'].entries()){
 const w=await SpreadsheetFile.importXlsx(await FileBlob.load(dir+file));let sh=w.worksheets.items[0];sh.getUsedRange().format.font={name:'Arial',size:10};sh.getRange('A9').values=[['Source']];sh.getRange('A10').values=[[sourceNotes[i]]];sh.getRange('A9:B10').format.font={name:'Arial',size:10};sh.getRange('A:A').format.columnWidth=35;sh.getRange('B:B').format.columnWidth=25;await(await SpreadsheetFile.exportXlsx(w)).save(dir+'noted-'+file);
}
execFileSync('python3',['-c',`from zipfile import ZipFile
from pathlib import Path
d=Path(${JSON.stringify(dir)})
with ZipFile(d/'candidate.pptx') as src,ZipFile(d/'annotated.pptx','w') as dst:
 for n in src.namelist():
  data=(d/('noted-'+n.split('/')[-1])).read_bytes() if n.endswith('.xlsx') else src.read(n)
  dst.writestr(n,data)
`]);
const skill=process.env.PRESENTATION_SKILL_DIR;if(!skill)throw new Error('Set PRESENTATION_SKILL_DIR');const {finalizePresentation}=await import(skill+'/container_tools/artifact_tool_utils.mjs');
console.log(await finalizePresentation({workspaceDir:workspace,candidatePath:dir+'annotated.pptx',finalPath:root+'case-study/caremetrics-case-study-v2.pptx',pythonExecutable:process.env.RUNTIME_PYTHON,integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...[2,4,7,8].flatMap(n=>['--require-native-table-slide',String(n)])],requestedContentSlideCount:9,requiredNativeTableOwnerSlides:[2,4,7,8],requiredNativeChartOwnerSlides:[5,6],fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,receiptPath:dir+'validation.json'}));
const final=await PresentationFile.importPptx(await FileBlob.load(root+'case-study/caremetrics-case-study-v2.pptx'));
for(const [i,slide] of final.slides.items.entries()){const png=await final.export({slide,format:'png',scale:1});await fs.writeFile(dir+`slide-${i+1}.png`,new Uint8Array(await png.arrayBuffer()));}

await fs.rename(root+'case-study/caremetrics-case-study-v2.pptx',root+'case-study/caremetrics-case-study.pptx');

// Keep the full build receipt in the local workspace. Only publish portable evidence.
const receipt = JSON.parse(await fs.readFile(dir + 'validation.json', 'utf8'));
if (receipt.firstPartyImport) {
  delete receipt.firstPartyImport.runtimeNodeModules;
  delete receipt.firstPartyImport.nodeExecutable;
}
await fs.writeFile(root + 'reports/presentation-validation.json', JSON.stringify(receipt, null, 2) + '\n');
