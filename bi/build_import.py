"""Generate an offline Power BI import kit and check it against the local release database."""
import argparse
import csv
import json
import math
import re
import statistics
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.analytics import rows
from scripts.build_operational_case import build, validate

BI = ROOT / 'bi'
DATA = BI / 'data'
LINKS = {
    'fact_hospital_performance': {'dim_hospital':'ccn', 'dim_measure':'measure_id',
                                  'dim_reporting_period':'period_id', 'source_snapshot':'snapshot_id'},
    'fact_benchmark': {'dim_measure':'measure_id', 'dim_reporting_period':'period_id',
                       'source_snapshot':'snapshot_id'},
    'ed_encounter': {'ed_shift':'shift_id'},
}
INTEGER = {'source_row','profile_source_row','rows','count','start_hour'}
NUMBER = {'value','overall_rating','minimum','maximum','wait_minutes','length_of_stay_minutes','boarding_minutes'}
DATES = {'start_date','end_date','released'}


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))


def csv_text(records):
    import io
    buf = io.StringIO()
    writer = csv.DictWriter(buf,fieldnames=list(records[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    return buf.getvalue()


def compare_sql(name, source, query):
    """Compare the full row multiset, with empty strings for exported SQL NULLs."""
    data = rows(query)
    fields = list(source[0])
    def normalized(records):
        return sorted(tuple('' if row[k] is None else str(row[k]) for k in fields) for row in records)
    if normalized(data) != normalized(source):
        raise ValueError(f'{name} differs from SQL. Rebuild and review the extract.')


def clinical():
    queries = {
        'dim_hospital':"SELECT * FROM current_hospital WHERE state='CA'",
        'dim_measure':'SELECT * FROM dim_measure',
        'dim_reporting_period':'SELECT * FROM dim_reporting_period',
        'source_snapshot':'SELECT * FROM source_snapshot',
        'fact_hospital_performance':"SELECT * FROM analytics_performance WHERE state='CA'",
        'fact_benchmark':"SELECT * FROM fact_benchmark WHERE geography IN ('CA','US')",
        'fact_data_quality':'SELECT rule,severity,count(*) AS count FROM fact_data_quality GROUP BY rule,severity',
    }
    tables = {}
    for name,query in queries.items():
        table = read(DATA/(name+'.csv'))
        compare_sql(name,table,query)
        tables[name] = table
    facts = tables['fact_hospital_performance']
    refs = tables['fact_benchmark']
    assert len({(f['ccn'],f['measure_id'],f['period_id']) for f in facts}) == len(facts) == 15534
    assert len({(r['geography'],r['measure_id'],r['period_id']) for r in refs}) == len(refs) == 66
    assert len({f['ccn'] for f in facts}) == 336
    checks = []
    for mid,pid,expected in [('READM_30_HF','2023-07-01_2025-06-30',(22,21.3,None,273)),
                             ('H_HSP_RATING_9_10','2025-01-01_2025-12-31',(57,72,67,299))]:
        cohort = [r for r in facts if (r['measure_id'],r['period_id'])==(mid,pid)]
        numeric = [float(r['value']) for r in cohort if r['value']!='']
        us_ca = {r['geography']:float(r['value']) for r in refs
                 if (r['measure_id'],r['period_id'])==(mid,pid) and r['value']!=''}
        value, = [float(r['value']) for r in cohort if r['ccn']=='050133']
        assert (value,us_ca['US'],us_ca.get('CA'),len(numeric)) == expected
        checks.append(dict(measure=mid,period=pid,ccn='050133',value=value,official=us_ca,
                           numeric=len(numeric),supported=len(cohort),mean=statistics.mean(numeric)))
    return tables, checks


def synthetic():
    folder = ROOT/'operational-case/synthetic'
    raw = read(folder/'encounters.csv')
    accepted, rejected = validate(raw)
    with TemporaryDirectory() as tmp:
        sql = build(raw,Path(tmp)/'synthetic.db')
    assert (len(raw),len(accepted),len(rejected))==(4332,4303,29)
    for shift in sql['shift_metrics']:
        cohort = [r for r in accepted if r['shift_id']==shift['shift_id']]
        waits = sorted(r['wait_minutes'] for r in cohort if r['wait_minutes'] is not None)
        assert len(cohort)==shift['arrivals'] and len(waits)==shift['numeric_wait_n']
        assert math.isclose(statistics.median(waits),shift['median_wait_minutes'])
        assert waits[math.ceil(.9*len(waits))-1]==shift['p90_wait_minutes']
    return {'ed_shift':read(folder/'shifts.csv'), 'ed_encounter':accepted,
            'ed_exception':[{k:r[k] for k in ('source_row','encounter_id','rule')} for r in rejected]}


def types(field):
    if field in INTEGER:return 'Int64.Type','int64'
    if field in NUMBER:return 'type number','double'
    if field in DATES:return 'type date','dateTime'
    return 'type text','string'


def measure_format(name):
    if name in ('Numeric coverage','ED missing share'):return '0.0%'
    if name=='Comparable selection':return None
    if name in ('HF readmissions','Rating nine or ten'):return '0.0"%"'
    if name.startswith(('Gap ','Rating US','HF US')):return '+0.000;-0.000;0.000'
    if name in ('Hospital value','US published','CA published','CA facility mean'):return '0.000'
    if name=='ED median minutes':return '0.0'
    return '#,0'


def generate():
    tables, checks = clinical()
    tables.update(synthetic())
    files = {DATA/(name+'.csv'):csv_text(data) for name,data in tables.items() if name.startswith('ed_')}
    measures = [line.split(' = ',1) for line in (BI/'measures.dax').read_text().splitlines()
                if line.strip() and not line.startswith('//')]
    function = '\n'.join((BI/'PowerQuery.m').read_text().splitlines()[1:])
    script = ['createOrReplace', '', r'	expression DataFolder = "C:\CareMetrics\data\" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
              '', '\texpression LoadCsv =', *['\t\t'+s for s in function.splitlines()]]
    for name, table in tables.items():
        fields = list(table[0])
        schema = ', '.join('{"'+k+'", '+types(k)[0]+'}' for k in fields)
        query = f'LoadCsv("{name}.csv", {{{schema}}}, {len(table)})'
        if name=='dim_hospital':
            ccns = sorted({r['ccn'] for r in tables['fact_hospital_performance']})
            allowed = '{'+','.join(json.dumps(v) for v in ccns)+'}'
            query = f'Table.SelectRows({query}, each List.Contains({allowed}, [ccn]))'
        files[BI/'queries'/(name+'.m')] = query+'\n'
        script += ['', '\ttable '+name]
        for k in fields:
            script += ['',f"\t\tcolumn '{k}'",'\t\t\tdataType: '+types(k)[1],'\t\t\tsummarizeBy: none','\t\t\tsourceColumn: '+k]
        for label,expression in measures:
            owner = 'ed_encounter' if label.startswith('ED ') else 'fact_hospital_performance'
            if owner!=name:continue
            for table_name,key in re.findall(r'(\w+)\[(\w+)\]',expression):
                assert key in tables[table_name][0], (table_name,key)
            script += ['',f"\t\tmeasure '{label}' = {expression}"]
            fmt = measure_format(label)
            if fmt:script += ['\t\t\tformatString: '+fmt]
        script += ['',f'\t\tpartition {name} = m','\t\t\tmode: import','\t\t\tsource =','\t\t\t\t'+query]
    for fact, dimensions in LINKS.items():
        for dimension,key in dimensions.items():
            keys = {r[key] for r in tables[dimension]}
            assert len(keys)==len(tables[dimension]) and '' not in keys
            assert all(r[key] in keys for r in tables[fact])
            script += ['',f'\trelationship {fact}_{dimension}',f'\t\tfromColumn: {fact}.{key}',f'\t\ttoColumn: {dimension}.{key}']
    files[BI/'CareMetrics.tmdl'] = '\n'.join(script)+'\n'
    result = dict(csv_rows={n:len(t) for n,t in tables.items()},relationships=sum(map(len,LINKS.values())),
                  measures=len(measures),clinical=checks,
                  ed_numeric=sum(r['wait_minutes'] is not None for r in tables['ed_encounter']),
                  boundary='SQL and extract checks plus generated file parity. Native Desktop refresh, DAX and report visuals require Windows acceptance.')
    files[BI/'verification.json'] = json.dumps(result,indent=2)+'\n'
    return files


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true',help='compare without overwriting')
    args = parser.parse_args()
    for path, content in generate().items():
        if args.check:
            if path.read_text(encoding='utf-8')!=content:raise SystemExit('Stale file: '+path.name)
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_text(content,encoding='utf-8')
    print('Checked seven SQL extracts, four synthetic shift summaries and eight relationship keys.')
