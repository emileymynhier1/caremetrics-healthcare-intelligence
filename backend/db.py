"""Portable SQLAlchemy model. PostgreSQL is the deployment database; SQLite is local fallback."""
import os
from pathlib import Path
from sqlalchemy import (create_engine, MetaData, Table, Column, String, Text, Float, Integer, ForeignKey, UniqueConstraint, CheckConstraint, event, Index)
ROOT=Path(__file__).resolve().parents[1]
metadata=MetaData()
hospital=Table('dim_hospital',metadata,Column('ccn',String(6),primary_key=True),Column('name',Text,nullable=False),Column('state',String(2)),Column('city',Text),Column('address',Text),Column('hospital_type',Text),Column('system',Text),Column('system_evidence',Text),Column('overall_rating',Float))
measure=Table('dim_measure',metadata,Column('measure_id',String(100),primary_key=True),Column('name',Text),Column('category',Text),Column('unit',Text),Column('direction',Text),Column('definition',Text),Column('methodology_url',Text),Column('minimum',Float),Column('maximum',Float))
period=Table('dim_reporting_period',metadata,Column('period_id',String(100),primary_key=True),Column('start_date',String(10)),Column('end_date',String(10)),Column('label',Text))
snapshot=Table('source_snapshot',metadata,Column('snapshot_id',String(64),primary_key=True),Column('dataset_id',String(20),nullable=False),Column('title',Text),Column('url',Text),Column('landing_page',Text),Column('retrieved_at',Text),Column('released',Text),Column('sha256',String(64)),Column('rows',Integer),Column('columns_json',Text),Column('path',Text))
profile=Table('dim_hospital_profile',metadata,Column('ccn',ForeignKey('dim_hospital.ccn'),primary_key=True),Column('snapshot_id',ForeignKey('source_snapshot.snapshot_id'),primary_key=True),Column('name',Text),Column('state',Text),Column('city',Text),Column('hospital_type',Text),Column('ownership',Text),Column('emergency_services',Text),Column('county',Text),Column('birthing_friendly',Text),Column('source_row',Integer))
fact=Table('fact_hospital_performance',metadata,Column('id',String(64),primary_key=True),Column('ccn',ForeignKey('dim_hospital.ccn'),nullable=False),Column('measure_id',ForeignKey('dim_measure.measure_id'),nullable=False),Column('period_id',ForeignKey('dim_reporting_period.period_id'),nullable=False),Column('snapshot_id',ForeignKey('source_snapshot.snapshot_id'),nullable=False),Column('value',Float),Column('raw_value',Text),Column('value_status',Text),Column('footnote',Text),Column('footnote_text',Text),Column('comparison',Text),Column('denominator',Text),Column('lower_estimate',Text),Column('higher_estimate',Text),Column('source_row',Integer),Column('payload',Text),UniqueConstraint('ccn','measure_id','period_id','snapshot_id'),CheckConstraint("value_status != 'available' OR value IS NOT NULL"))
Index('ix_fact_measure_period',fact.c.measure_id,fact.c.period_id);Index('ix_fact_ccn',fact.c.ccn)
benchmark=Table('fact_benchmark',metadata,Column('id',String(64),primary_key=True),Column('measure_id',ForeignKey('dim_measure.measure_id')),Column('period_id',ForeignKey('dim_reporting_period.period_id')),Column('geography',Text),Column('value',Float),Column('raw_value',Text),Column('method',Text),Column('snapshot_id',ForeignKey('source_snapshot.snapshot_id')),Column('footnote',Text),Column('source_row',Integer))
quality=Table('fact_data_quality',metadata,Column('id',String(64),primary_key=True),Column('snapshot_id',ForeignKey('source_snapshot.snapshot_id')),Column('source_row',Integer),Column('ccn',Text),Column('measure_id',Text),Column('rule',Text),Column('severity',Text),Column('message',Text),Column('payload',Text),Column('status',Text,default='open'),Column('resolution',Text,default=''))
initiative=Table('quality_initiative',metadata,Column('id',String(40),primary_key=True),Column('ccn',ForeignKey('dim_hospital.ccn')),Column('measure_id',ForeignKey('dim_measure.measure_id')),Column('period_id',ForeignKey('dim_reporting_period.period_id')),Column('title',Text),Column('baseline',Float),Column('target',Float),Column('owner_role',Text),Column('status',Text),Column('hypothesis',Text),Column('actions_json',Text),Column('cycles_json',Text),Column('created_at',Text),Column('updated_at',Text))
audit=Table('audit_log',metadata,Column('id',String(40),primary_key=True),Column('timestamp',Text),Column('role',Text),Column('action',Text),Column('object_id',Text),Column('detail',Text))
report_schedule=Table('report_schedule',metadata,Column('id',String(40),primary_key=True),Column('report_type',Text),Column('cadence',Text),Column('recipient_roles',Text),Column('next_due',Text),Column('status',Text))
run=Table('pipeline_run',metadata,Column('id',String(40),primary_key=True),Column('timestamp',Text),Column('duration_seconds',Float),Column('summary_json',Text))

def make_engine(url=None):
    url=url or os.getenv('DATABASE_URL',f'sqlite:///{ROOT / "data/processed/caremetrics.db"}')
    engine=create_engine(url,connect_args={'check_same_thread':False} if url.startswith('sqlite') else {},pool_pre_ping=True)
    if url.startswith('sqlite'):
        @event.listens_for(engine,'connect')
        def set_fk(conn,_): conn.execute('PRAGMA foreign_keys=ON');conn.execute('PRAGMA journal_mode=WAL')
    return engine
engine=make_engine()
def init_db(): metadata.create_all(engine)
