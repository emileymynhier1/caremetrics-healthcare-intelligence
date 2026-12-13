-- Additive PostgreSQL migration; source snapshots remain immutable.
-- The portable SQLAlchemy metadata creates the same table during ingestion.
CREATE TABLE IF NOT EXISTS dim_hospital_profile (
 ccn VARCHAR(6) REFERENCES dim_hospital(ccn),
 snapshot_id VARCHAR(64) REFERENCES source_snapshot(snapshot_id),
 name TEXT, state TEXT, city TEXT, hospital_type TEXT, ownership TEXT,
 emergency_services TEXT, county TEXT, birthing_friendly TEXT, source_row INTEGER,
 PRIMARY KEY (ccn, snapshot_id)
);
-- Run python -m etl.pipeline to backfill from a checksummed directory and rebuild views.
