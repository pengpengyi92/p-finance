-- V1 schema generated from SQLAlchemy models. Normally create using FinancialDatabase.

CREATE TABLE financial_facts (
	id INTEGER NOT NULL, 
	ticker VARCHAR NOT NULL, 
	company VARCHAR NOT NULL, 
	industry VARCHAR NOT NULL, 
	period_end VARCHAR(10) NOT NULL, 
	statement VARCHAR NOT NULL, 
	metric VARCHAR NOT NULL, 
	value FLOAT, 
	currency VARCHAR NOT NULL, 
	unit VARCHAR NOT NULL, 
	period_type VARCHAR NOT NULL, 
	source_url VARCHAR NOT NULL, 
	disclosed_on VARCHAR NOT NULL, 
	source_update_on VARCHAR NOT NULL, 
	available_on VARCHAR NOT NULL, 
	raw_metric VARCHAR NOT NULL, 
	scope VARCHAR NOT NULL, 
	source_record_json VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_fact_vintage UNIQUE (ticker, period_end, statement, metric, period_type, available_on)
);

CREATE INDEX idx_facts_disclosure ON financial_facts (available_on);

CREATE INDEX idx_facts_period ON financial_facts (ticker, period_end);

CREATE TABLE quarter_facts (
	id INTEGER NOT NULL, 
	ticker VARCHAR NOT NULL, 
	company VARCHAR NOT NULL, 
	industry VARCHAR NOT NULL, 
	period_end VARCHAR(10) NOT NULL, 
	statement VARCHAR NOT NULL, 
	metric VARCHAR NOT NULL, 
	value FLOAT, 
	currency VARCHAR NOT NULL, 
	unit VARCHAR NOT NULL, 
	state VARCHAR NOT NULL, 
	derived_from VARCHAR NOT NULL, 
	scope VARCHAR NOT NULL, 
	source_url VARCHAR NOT NULL, 
	disclosed_on VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_quarter_fact UNIQUE (ticker, period_end, statement, metric)
);

CREATE INDEX idx_q_point ON quarter_facts (ticker, period_end);
