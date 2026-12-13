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
