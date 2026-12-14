"""Fail-closed contracts for the 21 explicitly supported CMS distributions."""
import csv
import hashlib
import json
from pathlib import Path

DATES = {'Start Date', 'End Date'}
MEASURE = {'Measure ID', 'Measure Name'} | DATES
REQUIRED = {
    'xubh-q36u': {'Facility ID', 'Facility Name', 'State', 'City/Town', 'Address',
                  'Hospital Type', 'Hospital overall rating', 'Hospital Ownership',
                  'Emergency Services', 'County/Parish',
                  'Meets criteria for birthing friendly designation'},
    'y9us-9xdf': {'Footnote', 'Footnote Text'},
    '4j6d-yzce': MEASURE,
    'ynj2-r877': MEASURE | {'Facility ID', 'Score'},
    '632h-zaca': MEASURE | {'Facility ID', 'Score'},
    'qqw3-t4ie': MEASURE | {'National Rate'},
    'cvcs-xecj': MEASURE | {'National Rate'},
    'bs2r-24vh': MEASURE | {'State', 'Number of Hospitals Same'},
    '4gkm-5ypv': MEASURE | {'State', 'Number of Hospitals Same'},
    '77hc-ibv8': MEASURE | {'Facility ID', 'Score'},
    'yd3s-jyhd': MEASURE | {'Score'},
    'k2ze-bqvw': MEASURE | {'State', 'Score'},
    'yv7e-xc69': MEASURE | {'Facility ID', 'Score'},
    'isrn-hqyy': MEASURE | {'Score'},
    'apyc-v239': MEASURE | {'State', 'Score'},
    'dgck-syfz': DATES | {'Facility ID', 'HCAHPS Measure ID', 'HCAHPS Question', 'HCAHPS Answer Percent'},
    '99ue-w85f': DATES | {'HCAHPS Measure ID', 'HCAHPS Question', 'HCAHPS Answer Percent'},
    '84jm-wiui': DATES | {'State', 'HCAHPS Measure ID', 'HCAHPS Question', 'HCAHPS Answer Percent'},
    '9n3s-kdb3': DATES | {'Facility ID', 'Measure Name', 'Excess Readmission Ratio'},
    'yq43-i98g': {'Facility ID', 'Fiscal Year', 'Total HAC Score'},
    'ypbt-wvdk': {'Facility ID', 'Fiscal Year', 'Total Performance Score'},
}


def preflight(root: Path, manifests: list[dict]) -> None:
    """Validate *all* raw inputs, including previously ingested snapshots, before use."""
    seen = set()
    for source in manifests:
        dataset = source['id']
        if dataset in seen or dataset not in REQUIRED:
            raise ValueError(f'Duplicate or unsupported source contract: {dataset}')
        seen.add(dataset)
        path = (root / source['path']).resolve()
        if not path.is_relative_to(root.resolve()):
            raise ValueError(f'Source path escapes project: {dataset}')
        with path.open('rb') as stream:
            checksum = hashlib.file_digest(stream, 'sha256').hexdigest()
        if checksum != source['sha256']:
            raise ValueError(f'Checksum mismatch: {dataset}')
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.reader(stream)
            columns = next(reader, [])
            rows = sum(1 for _ in reader)
        missing = REQUIRED[dataset] - set(columns)
        if missing:
            raise ValueError(f'Required schema fields absent: {dataset}: {sorted(missing)}')
        if columns != source['columns'] or len(columns) != len(set(columns)):
            raise ValueError(f'Manifest/header schema mismatch: {dataset}')
        if rows != source['rows']:
            raise ValueError(f'Manifest row count mismatch: {dataset}')
    catalog = root / 'etl/sources.json'
    if catalog.exists():
        configured = [d['identifier'] for d in json.loads(catalog.read_text())]
        if set(configured) != seen or len(configured) != len(seen):
            raise ValueError('Incomplete or duplicate configured distribution set')
        pinned = json.loads((root / 'provenance/manifest.json').read_text())
        fields = ('id','sha256','rows','columns','url','landing_page','released','path')
        def signature(items):
            return sorted([[item[k] for k in fields] for item in items])
        if signature(pinned) != signature(manifests):
            raise ValueError('Active sources differ from reviewed provenance')
    if not {'xubh-q36u', 'y9us-9xdf'}.issubset(seen):
        raise ValueError('Directory and footnote sources are required')
