-- Initial PostgreSQL schema. Generated from backend/db.py; migration 001.

CREATE TABLE audit_log (
	id VARCHAR(40) NOT NULL, 
	timestamp TEXT, 
	role TEXT, 
	action TEXT, 
	object_id TEXT, 
	detail TEXT, 
	PRIMARY KEY (id)
)

;

CREATE TABLE dim_hospital (
	ccn VARCHAR(6) NOT NULL, 
	name TEXT NOT NULL, 
	state VARCHAR(2), 
	city TEXT, 
	address TEXT, 
	hospital_type TEXT, 
	system TEXT, 
	system_evidence TEXT, 
	overall_rating FLOAT, 
	PRIMARY KEY (ccn)
)

;

CREATE TABLE dim_measure (
	measure_id VARCHAR(100) NOT NULL, 
	name TEXT, 
	category TEXT, 
	unit TEXT, 
	direction TEXT, 
	definition TEXT, 
	methodology_url TEXT, 
	minimum FLOAT, 
	maximum FLOAT, 
	PRIMARY KEY (measure_id)
)

;

CREATE TABLE dim_reporting_period (
	period_id VARCHAR(100) NOT NULL, 
	start_date VARCHAR(10), 
	end_date VARCHAR(10), 
	label TEXT, 
	PRIMARY KEY (period_id)
)

;

CREATE TABLE pipeline_run (
	id VARCHAR(40) NOT NULL, 
	timestamp TEXT, 
	duration_seconds FLOAT, 
	summary_json TEXT, 
	PRIMARY KEY (id)
)

;

CREATE TABLE report_schedule (
	id VARCHAR(40) NOT NULL, 
	report_type TEXT, 
	cadence TEXT, 
	recipient_roles TEXT, 
	next_due TEXT, 
	status TEXT, 
	PRIMARY KEY (id)
)

;

CREATE TABLE source_snapshot (
	snapshot_id VARCHAR(64) NOT NULL, 
	dataset_id VARCHAR(20) NOT NULL, 
	title TEXT, 
	url TEXT, 
	landing_page TEXT, 
	retrieved_at TEXT, 
	released TEXT, 
	sha256 VARCHAR(64), 
	rows INTEGER, 
	columns_json TEXT, 
	path TEXT, 
	PRIMARY KEY (snapshot_id)
)

;

CREATE TABLE fact_benchmark (
	id VARCHAR(64) NOT NULL, 
	measure_id VARCHAR(100), 
	period_id VARCHAR(100), 
	geography TEXT, 
	value FLOAT, 
	raw_value TEXT, 
	method TEXT, 
	snapshot_id VARCHAR(64), 
	footnote TEXT, 
	source_row INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(measure_id) REFERENCES dim_measure (measure_id), 
	FOREIGN KEY(period_id) REFERENCES dim_reporting_period (period_id), 
	FOREIGN KEY(snapshot_id) REFERENCES source_snapshot (snapshot_id)
)

;

CREATE TABLE fact_data_quality (
	id VARCHAR(64) NOT NULL, 
	snapshot_id VARCHAR(64), 
	source_row INTEGER, 
	ccn TEXT, 
	measure_id TEXT, 
	rule TEXT, 
	severity TEXT, 
	message TEXT, 
	payload TEXT, 
	status TEXT, 
	resolution TEXT, 
	PRIMARY KEY (id), 
	FOREIGN KEY(snapshot_id) REFERENCES source_snapshot (snapshot_id)
)

;

CREATE TABLE fact_hospital_performance (
	id VARCHAR(64) NOT NULL, 
	ccn VARCHAR(6) NOT NULL, 
	measure_id VARCHAR(100) NOT NULL, 
	period_id VARCHAR(100) NOT NULL, 
	snapshot_id VARCHAR(64) NOT NULL, 
	value FLOAT, 
	raw_value TEXT, 
	value_status TEXT, 
	footnote TEXT, 
	footnote_text TEXT, 
	comparison TEXT, 
	denominator TEXT, 
	lower_estimate TEXT, 
	higher_estimate TEXT, 
	source_row INTEGER, 
	payload TEXT, 
	PRIMARY KEY (id), 
	UNIQUE (ccn, measure_id, period_id, snapshot_id), 
	CHECK (value_status != 'available' OR value IS NOT NULL), 
	FOREIGN KEY(ccn) REFERENCES dim_hospital (ccn), 
	FOREIGN KEY(measure_id) REFERENCES dim_measure (measure_id), 
	FOREIGN KEY(period_id) REFERENCES dim_reporting_period (period_id), 
	FOREIGN KEY(snapshot_id) REFERENCES source_snapshot (snapshot_id)
)

;
CREATE INDEX ix_fact_measure_period ON fact_hospital_performance (measure_id, period_id);
CREATE INDEX ix_fact_ccn ON fact_hospital_performance (ccn);

CREATE TABLE quality_initiative (
	id VARCHAR(40) NOT NULL, 
	ccn VARCHAR(6), 
	measure_id VARCHAR(100), 
	period_id VARCHAR(100), 
	title TEXT, 
	baseline FLOAT, 
	target FLOAT, 
	owner_role TEXT, 
	status TEXT, 
	hypothesis TEXT, 
	actions_json TEXT, 
	cycles_json TEXT, 
	created_at TEXT, 
	updated_at TEXT, 
	PRIMARY KEY (id), 
	FOREIGN KEY(ccn) REFERENCES dim_hospital (ccn), 
	FOREIGN KEY(measure_id) REFERENCES dim_measure (measure_id), 
	FOREIGN KEY(period_id) REFERENCES dim_reporting_period (period_id)
)

;
