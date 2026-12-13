"""Reconcile stored identities and values against original CSV rows."""
import csv
import hashlib
import json
import re
from datetime import datetime
from sqlalchemy import text
from etl.pipeline import parse_value


def source_projection(dataset, row):
    measure = row.get('Measure ID', row.get('HCAHPS Measure ID', row.get('Measure Name', '')))
    raw = row.get('Score', row.get('National Rate', row.get('HCAHPS Answer Percent', row.get('Excess Readmission Ratio', ''))))
    if dataset in {'yq43-i98g', 'ypbt-wvdk'}:
        measure, field = ('HAC_TOTAL', 'Total HAC Score') if dataset == 'yq43-i98g' else ('HVBP_TPS', 'Total Performance Score')
        raw, period = row[field], 'FY' + row['Fiscal Year']
    else:
        dates = []
        for field in ['Start Date', 'End Date']:
            for fmt in ['%m/%d/%Y', '%Y-%m-%d']:
                try:
                    dates.append(datetime.strptime(row[field], fmt).date().isoformat())
                    break
                except ValueError:
                    continue
            else:
                raise AssertionError(f'Invalid source period: {row[field]}')
        period = '_'.join(dates)
    return measure, period, raw


def check_record(dataset, source, stored, *, benchmark=False):
    measure, period, raw = source_projection(dataset, source)
    assert (stored['measure_id'], stored['period_id'], stored['raw_value']) == (measure, period, raw), 'Source identity/value mismatch'
    value, status = parse_value(raw)
    assert stored['value'] == value, 'Source numeric value mismatch'
    if benchmark:
        assert stored['geography'] == source.get('State', 'US'), 'Source geography mismatch'
    else:
        assert stored['ccn'] == source['Facility ID'], 'Source facility mismatch'
        assert json.loads(stored['payload']) == source, 'Source payload mismatch'
        footnote = source.get('Footnote', source.get('HCAHPS Answer Percent Footnote', source.get('Total HAC Score Footnote', '')))
        assert stored['footnote'] == footnote, 'Source footnote mismatch'
        if status == 'unavailable' and '1' in re.split(r'[,; ]+', footnote or ''):
            status = 'suppressed'
        assert stored['value_status'] == status, 'Source missingness mismatch'
        assert stored['denominator'] == source.get('Denominator', source.get('Sample', source.get('Number of Discharges', source.get('Number of Completed Surveys', '')))), 'Source denominator mismatch'
        assert stored['lower_estimate'] == source.get('Lower Estimate', '')
        assert stored['higher_estimate'] == source.get('Higher Estimate', '')


def reconcile(engine, root):
    expected = {'facts': 0, 'benchmarks': 0, 'nulls': 0}
    matched = {'facts': 0, 'benchmarks': 0}
    with engine.connect() as connection:
        snapshots = list(connection.execute(text('SELECT * FROM source_snapshot')).mappings())
        for snapshot in snapshots:
            path = root / snapshot['path']
            with path.open('rb') as stream:
                assert hashlib.file_digest(stream, 'sha256').hexdigest() == snapshot['sha256'], 'Source checksum mismatch'
            params = {'snapshot': snapshot['snapshot_id']}
            facts = {r['source_row']: dict(r) for r in connection.execute(text('SELECT * FROM fact_hospital_performance WHERE snapshot_id=:snapshot'), params).mappings()}
            refs = {r['source_row']: dict(r) for r in connection.execute(text('SELECT * FROM fact_benchmark WHERE snapshot_id=:snapshot'), params).mappings()}
            expected['facts'] += len(facts); expected['benchmarks'] += len(refs)
            expected['nulls'] += sum(r['value'] is None for r in facts.values())
            with path.open(encoding='utf-8-sig', newline='') as stream:
                reader = csv.DictReader(stream)
                assert reader.fieldnames == json.loads(snapshot['columns_json']), 'Source columns mismatch'
                count = 0
                for line, row in enumerate(reader, 2):
                    count += 1
                    if line in facts:
                        check_record(snapshot['dataset_id'], row, facts[line]); matched['facts'] += 1
                    if line in refs:
                        check_record(snapshot['dataset_id'], row, refs[line], benchmark=True); matched['benchmarks'] += 1
                assert count == snapshot['rows'], 'Source row count mismatch'
    assert matched['facts'] == expected['facts'] and matched['benchmarks'] == expected['benchmarks'], 'Missing original source rows'
    return {'fact_values_and_original_rows_reconciled': matched['facts'], 'null_values_preserved': expected['nulls'], 'official_benchmarks_reconciled': matched['benchmarks'], 'source_distributions_verified': len(snapshots), 'scope': 'Original checksummed CSV identities, periods, values, geography, missingness and fact payloads; all loaded snapshots.'}


if __name__=='__main__':
    from backend.db import engine, ROOT
    print(json.dumps(reconcile(engine, ROOT), indent=2))
