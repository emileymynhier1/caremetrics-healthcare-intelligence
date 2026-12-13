"""Verify committed public snapshot integrity without a local CMS database."""
import hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'frontend/public'
manifest=json.loads((root/'data/manifest.json').read_text())
datasets={'catalog.json','performance.json','issues.json','interoperability.json','operations.json'}
assert manifest['schema_version']==2
assert set(manifest['files'])==datasets, 'Unexpected public dataset inventory'
assert not any(p.is_symlink() for p in root.rglob('*')), 'Public assets must be regular files'
allowed={'data/manifest.json',*(f'data/{n}' for n in datasets),
 'reports/clinical-executive-brief.pdf','reports/clinical-analytical-report.pdf',
 'reports/clinical-case-study.pptx','reports/caremetrics-analysis.xlsx',
 'reports/synthetic-operational-report.pdf','media/caremetrics-product-tour.mp4',
 'media/caremetrics-product-tour.vtt'}
actual={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}
assert actual==allowed,{'unexpected':sorted(actual-allowed),'missing':sorted(allowed-actual)}
for name,entry in manifest['files'].items():
    data=(root/'data'/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==entry['sha256'],name
    assert len(data)==entry['bytes'],name
print(f"Verified {len(manifest['files'])} committed public data files")

# Read the distributed bytes before any generator can overwrite a bad checkout.
repo = Path(__file__).resolve().parents[1]
case = repo / 'operational-case'
source = case / 'synthetic' / 'encounters.csv'
digest = hashlib.sha256(source.read_bytes()).hexdigest()
for record in (case / 'evidence.json', repo / 'reports' / 'operational-verification.json',
               root / 'data' / 'operations.json'):
    expected = json.loads(record.read_text(encoding='utf-8'))['source_sha256']
    if digest != expected:
        raise SystemExit(f"Synthetic encounter checksum differs from {record.relative_to(repo)}")
shifts = (case / 'synthetic' / 'shifts.csv').read_bytes()
if hashlib.sha256(shifts).hexdigest() != 'fe3387c14a64910d0eaed97d7f5a29bf746f8015c3354e355d2c7fb848b81403':
    raise SystemExit("Unexpected synthetic shift definitions or CSV encoding")
print("Verified the original synthetic encounter and shift files")
