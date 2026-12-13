"""Small deterministic credential-pattern scan; not a comprehensive security audit."""
import json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
patterns=[r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',r'gh[pousr]_[A-Za-z0-9]{30,}',r'AKIA[0-9A-Z]{16}',r'sk-proj-[A-Za-z0-9_-]{30,}',r'AIza[0-9A-Za-z_-]{35}']
files=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')
findings=[];count=0
for name in files:
    p=ROOT/name
    if not name or not p.is_file() or p.suffix.lower() in ['.pdf','.pptx','.xlsx','.png','.jpg','.xml']:continue
    try:s=p.read_text()
    except (UnicodeError,OSError):continue
    count+=1
    for i,pattern in enumerate(patterns):
        if re.search(pattern,s):findings.append({'file':name,'rule':i+1})
    if name.startswith('reports/') and re.search(r'(?i)(?:/(?:Users|home)/[^/\s]+/|[A-Z]:[\\/]+Users[\\/]+[^\\/\s]+[\\/]+|/private/var/folders/)',s):
        findings.append({'file':name,'rule':'local account path in report'})
result={'files_scanned':count,'findings':findings,'scope':'Known private-key and credential patterns in Git-eligible text, plus local account paths in text reports; no entropy, infrastructure or penetration testing.'}
(ROOT/'reports/secret-scan.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));raise SystemExit(bool(findings))
