"""Check local Markdown link targets in current Git-eligible documents."""
from pathlib import Path
import json,re,subprocess,urllib.parse
root=Path(__file__).resolve().parents[1]
names=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=root).decode().split('\0')
broken=[];checked=0
for name in sorted(set(names)):
    p=root/name
    if p.suffix!='.md' or not p.is_file():continue
    for raw in re.findall(r'\]\(([^)]+)\)',p.read_text()):
        target=raw.split(' "',1)[0].strip('<>')
        if re.match(r'[a-z]+:',target,re.I) or target.startswith('#'):continue
        target=urllib.parse.unquote(target.split('#',1)[0].split('?',1)[0])
        checked+=1
        if not (p.parent/target).exists():broken.append({'file':name,'target':target})
result={'local_targets_checked':checked,'broken':broken,'scope':'Markdown local file targets; external services and anchor existence are separate checks.'}
(root/'reports/document-links.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));raise SystemExit(bool(broken))
