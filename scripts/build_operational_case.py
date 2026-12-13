"""Reproducible synthetic ED workflow analysis; physically separate from CMS facts."""
import csv
import hashlib
import json
import random
import sqlite3
import sys
from datetime import datetime,timedelta
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.db import ROOT

SHIFTS=[{'shift_id':'synthetic-night','label':'Night (00–05)','start_hour':0},
        {'shift_id':'synthetic-morning','label':'Morning (06–11)','start_hour':6},
        {'shift_id':'synthetic-afternoon','label':'Afternoon (12–17)','start_hour':12},
        {'shift_id':'synthetic-evening','label':'Evening (18–23)','start_hour':18}]


def generate(seed=20261213,days=90):
    randomizer=random.Random(seed);records=[]
    for day in range(days):
        for i in range(48):
            index=day*48+i;hour=randomizer.choices(range(24),weights=[1]*6+[2]*6+[4]*6+[3]*6)[0]
            arrival=datetime(2026,1,1)+timedelta(days=day,hours=hour,minutes=randomizer.randint(0,59))
            shift=hour//6;wait=round(randomizer.gammavariate(2.3,13)+(40 if shift==2 else 14 if shift==3 else 0),1)
            disposition=randomizer.choices(['discharged','admitted','transferred','left_before_seen'],[68,22,5,5])[0]
            clinician=arrival+timedelta(minutes=wait)
            decision=clinician+timedelta(minutes=round(randomizer.uniform(60,240),1))
            departure=decision+timedelta(minutes=round(randomizer.uniform(90,360) if disposition=='admitted' else randomizer.uniform(10,55),1))
            if disposition=='left_before_seen':departure=arrival+timedelta(minutes=wait+randomizer.uniform(20,80))
            records.append({'encounter_id':f'synthetic-ed-{index:05d}','shift_id':SHIFTS[shift]['shift_id'],'arrival_time':arrival.isoformat(),'clinician_time':'' if disposition=='left_before_seen' else clinician.isoformat(),'decision_time':'' if disposition=='left_before_seen' else decision.isoformat(),'departure_time':departure.isoformat(),'disposition':disposition})
    if days>=1:
        for i in range(6):records[i]['departure_time']=(datetime.fromisoformat(records[i]['arrival_time'])-timedelta(minutes=5)).isoformat()
        for i in range(10,17):records[i]['disposition']='discharged';records[i]['clinician_time']=''
        for i in range(20,24):records[i]['shift_id']='synthetic-unknown'
        records.extend(dict(r) for r in records[-12:])
    return records


def validate(records):
    accepted=[];exceptions=[];seen=set();shift_ids={s['shift_id'] for s in SHIFTS}
    for row_number,source in enumerate(records,2):
        row=dict(source);rule=None
        if row['encounter_id'] in seen:rule='duplicate_encounter'
        seen.add(row['encounter_id'])
        if not rule and (not row['encounter_id'].startswith('synthetic-') or row['shift_id'] not in shift_ids):rule='synthetic_identity_or_shift'
        try:
            arrival=datetime.fromisoformat(row['arrival_time']);departure=datetime.fromisoformat(row['departure_time'])
            clinician=datetime.fromisoformat(row['clinician_time']) if row['clinician_time'] else None
            decision=datetime.fromisoformat(row['decision_time']) if row['decision_time'] else None
            if not rule and row['disposition']!='left_before_seen' and (not clinician or not decision):rule='missing_required_timestamp'
            if not rule and (departure<arrival or (clinician and not arrival<=clinician<=departure) or (decision and (not clinician or not clinician<=decision<=departure))):rule='timestamp_order'
            if not rule and row['disposition']=='left_before_seen' and (clinician or decision):rule='inconsistent_disposition'
            if not rule and row['disposition'] not in ['discharged','admitted','transferred','left_before_seen']:rule='unknown_disposition'
        except (ValueError,TypeError):rule=rule or 'invalid_timestamp'
        if rule:
            exceptions.append({'source_row':row_number,'encounter_id':row['encounter_id'],'rule':rule,'source':source});continue
        row.update(source_row=row_number,wait_minutes=(clinician-arrival).total_seconds()/60 if clinician else None,length_of_stay_minutes=(departure-arrival).total_seconds()/60,boarding_minutes=(departure-decision).total_seconds()/60 if row['disposition']=='admitted' else None)
        accepted.append(row)
    return accepted,exceptions


def build(records,database):
    accepted,exceptions=validate(records)
    with sqlite3.connect(database) as connection:
        connection.row_factory=sqlite3.Row;connection.execute('PRAGMA foreign_keys=ON')
        connection.executescript('''
        CREATE TABLE IF NOT EXISTS dim_shift(shift_id TEXT PRIMARY KEY,label TEXT NOT NULL,start_hour INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS encounter(encounter_id TEXT PRIMARY KEY,shift_id TEXT NOT NULL REFERENCES dim_shift(shift_id),arrival_time TEXT NOT NULL,clinician_time TEXT,decision_time TEXT,departure_time TEXT NOT NULL,disposition TEXT NOT NULL,source_row INTEGER NOT NULL,wait_minutes REAL CHECK(wait_minutes>=0),length_of_stay_minutes REAL CHECK(length_of_stay_minutes>=0),boarding_minutes REAL CHECK(boarding_minutes>=0));
        CREATE INDEX IF NOT EXISTS ix_operational_shift_wait ON encounter(shift_id,wait_minutes);
        CREATE TABLE IF NOT EXISTS exception(source_row INTEGER PRIMARY KEY,encounter_id TEXT,rule TEXT,source_json TEXT);
        ''')
        connection.execute('DELETE FROM encounter');connection.execute('DELETE FROM exception');connection.execute('DELETE FROM dim_shift')
        connection.executemany('INSERT INTO dim_shift VALUES(:shift_id,:label,:start_hour)',SHIFTS)
        connection.executemany('INSERT INTO encounter VALUES(:encounter_id,:shift_id,:arrival_time,:clinician_time,:decision_time,:departure_time,:disposition,:source_row,:wait_minutes,:length_of_stay_minutes,:boarding_minutes)',accepted)
        connection.executemany('INSERT INTO exception VALUES(:source_row,:encounter_id,:rule,:source_json)',[{**e,'source_json':json.dumps(e['source'])} for e in exceptions])
        assert connection.execute('PRAGMA foreign_key_check').fetchall()==[]
        result={name:[dict(r) for r in connection.execute((ROOT/'operational-case/sql'/f'{name}.sql').read_text())] for name in ['shift_metrics','daily_volume','boarding_cohorts']}
        result['query_plan']=[dict(r) for r in connection.execute("EXPLAIN QUERY PLAN SELECT encounter_id,wait_minutes FROM encounter WHERE shift_id='synthetic-afternoon' ORDER BY wait_minutes LIMIT 10")]
    result.update(source_rows=len(records),accepted_encounters=len(accepted),quarantined_rows=len(exceptions),exceptions=exceptions)
    return result


def main():
    folder=ROOT/'operational-case';(folder/'synthetic').mkdir(parents=True,exist_ok=True)
    records=generate();source=folder/'synthetic/encounters.csv'
    with source.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(records[0]),lineterminator='\r\n');writer.writeheader();writer.writerows(records)
    with (folder/'synthetic/shifts.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(SHIFTS[0]),lineterminator='\r\n');writer.writeheader();writer.writerows(SHIFTS)
    result=build(records,ROOT/'data/processed/synthetic-operations.db')
    result.update(scope='Entirely synthetic ED encounter scenario. No actual hospital, patient or operational improvement is represented.',seed=20261213,days=90,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),definitions={'wait':'Clinician first-contact timestamp minus arrival; excludes left-before-seen encounters, which remain in arrival counts.','length_of_stay':'Departure minus arrival for each accepted encounter.','boarding':'Departure minus admission decision for admitted encounters only; this is a scenario definition, not an asserted CMS metric.','left_before_seen':'Count of accepted left_before_seen encounters / all accepted arrivals × 100.','threshold':'240 minutes is a scenario investigation threshold, not a regulatory standard or clinical recommendation.','rolling_volume':'Mean over up to seven observed daily rows. Window count is disclosed; this generator includes every calendar day.'})
    (folder/'evidence.json').write_text(json.dumps(result,indent=2))
    (ROOT/'reports/operational-verification.json').write_text(json.dumps({k:result[k] for k in ['seed','days','source_rows','accepted_encounters','quarantined_rows','source_sha256','query_plan']},indent=2))
    print(json.dumps({k:result[k] for k in ['source_rows','accepted_encounters','quarantined_rows']},indent=2))

if __name__=='__main__':main()
