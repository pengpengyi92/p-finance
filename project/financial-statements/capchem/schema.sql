CREATE TABLE balance_sheet (
	ticker VARCHAR(32) NOT NULL, 
	fiscal_year INTEGER NOT NULL, 
	section VARCHAR(64) NOT NULL, 
	line_item VARCHAR(128) NOT NULL, 
	report_year INTEGER NOT NULL, 
	value NUMERIC(20, 3) NOT NULL, 
	unit VARCHAR(24) NOT NULL, 
	presentation VARCHAR(64) NOT NULL, 
	source_kind VARCHAR(48) NOT NULL, 
	source_url VARCHAR(512) NOT NULL, 
	source_label VARCHAR(256) NOT NULL, 
	PRIMARY KEY (ticker, fiscal_year, section, line_item, report_year), 
	CHECK (report_year >= fiscal_year)
);

CREATE TABLE cash_flow_statement (
	ticker VARCHAR(32) NOT NULL, 
	fiscal_year INTEGER NOT NULL, 
	section VARCHAR(64) NOT NULL, 
	line_item VARCHAR(128) NOT NULL, 
	report_year INTEGER NOT NULL, 
	value NUMERIC(20, 3) NOT NULL, 
	unit VARCHAR(24) NOT NULL, 
	presentation VARCHAR(64) NOT NULL, 
	source_kind VARCHAR(48) NOT NULL, 
	source_url VARCHAR(512) NOT NULL, 
	source_label VARCHAR(256) NOT NULL, 
	PRIMARY KEY (ticker, fiscal_year, section, line_item, report_year), 
	CHECK (report_year >= fiscal_year)
);

CREATE TABLE income_statement (
	ticker VARCHAR(32) NOT NULL, 
	fiscal_year INTEGER NOT NULL, 
	section VARCHAR(64) NOT NULL, 
	line_item VARCHAR(128) NOT NULL, 
	report_year INTEGER NOT NULL, 
	value NUMERIC(20, 3) NOT NULL, 
	unit VARCHAR(24) NOT NULL, 
	presentation VARCHAR(64) NOT NULL, 
	source_kind VARCHAR(48) NOT NULL, 
	source_url VARCHAR(512) NOT NULL, 
	source_label VARCHAR(256) NOT NULL, 
	PRIMARY KEY (ticker, fiscal_year, section, line_item, report_year), 
	CHECK (report_year >= fiscal_year)
);

CREATE VIEW annual_financial_metrics AS
WITH facts AS (
 SELECT ticker,fiscal_year,line_item,value FROM income_statement
 UNION ALL SELECT ticker,fiscal_year,line_item,value FROM balance_sheet
 UNION ALL SELECT ticker,fiscal_year,line_item,value FROM cash_flow_statement
), pivoted AS (
 SELECT ticker,fiscal_year,
    MAX(CASE WHEN line_item='revenue' THEN value END) AS revenue,
    MAX(CASE WHEN line_item='cost_of_revenue' THEN value END) AS cost_of_revenue,
    MAX(CASE WHEN line_item='operating_profit' THEN value END) AS operating_profit,
    MAX(CASE WHEN line_item='net_profit' THEN value END) AS net_profit,
    MAX(CASE WHEN line_item='parent_net_profit' THEN value END) AS parent_net_profit,
    MAX(CASE WHEN line_item='research_development_expenses' THEN value END) AS research_development_expenses,
    MAX(CASE WHEN line_item='operating_cash_flow' THEN value END) AS operating_cash_flow,
    MAX(CASE WHEN line_item='capital_expenditure' THEN value END) AS capital_expenditure,
    MAX(CASE WHEN line_item='total_current_assets' THEN value END) AS total_current_assets,
    MAX(CASE WHEN line_item='total_current_liabilities' THEN value END) AS total_current_liabilities,
    MAX(CASE WHEN line_item='total_liabilities' THEN value END) AS total_liabilities,
    MAX(CASE WHEN line_item='total_assets' THEN value END) AS total_assets
 FROM facts GROUP BY ticker,fiscal_year
)
SELECT *,
 revenue-cost_of_revenue AS gross_profit_cny,
 operating_cash_flow-capital_expenditure AS free_cash_flow_cny,
 1.0*(revenue-cost_of_revenue)/NULLIF(revenue,0) AS gross_margin,
 1.0*operating_profit/NULLIF(revenue,0) AS operating_margin,
 1.0*net_profit/NULLIF(revenue,0) AS net_margin,
 1.0*parent_net_profit/NULLIF(revenue,0) AS parent_net_margin,
 1.0*research_development_expenses/NULLIF(revenue,0) AS rd_intensity,
 1.0*operating_cash_flow/NULLIF(revenue,0) AS cfo_margin,
 1.0*(operating_cash_flow-capital_expenditure)/NULLIF(revenue,0) AS fcf_margin,
 1.0*operating_cash_flow/NULLIF(net_profit,0) AS cash_conversion,
 1.0*capital_expenditure/NULLIF(revenue,0) AS capex_intensity,
 1.0*total_current_assets/NULLIF(total_current_liabilities,0) AS current_ratio,
 1.0*total_liabilities/NULLIF(total_assets,0) AS liabilities_to_assets
FROM pivoted;
