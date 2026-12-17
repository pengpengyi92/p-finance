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
	PRIMARY KEY (ticker, fiscal_year, section, line_item, report_year), 
	CHECK (report_year >= fiscal_year)
);

CREATE VIEW annual_financial_metrics AS
WITH i AS (
  SELECT ticker, fiscal_year,
    MAX(CASE WHEN line_item='revenue' THEN value END) AS revenue,
    MAX(CASE WHEN line_item='gross_profit' THEN value END) AS gross_profit,
    MAX(CASE WHEN line_item='operating_profit' THEN value END) AS operating_profit,
    MAX(CASE WHEN line_item='net_profit' THEN value END) AS net_profit,
    MAX(CASE WHEN line_item='parent_net_profit' THEN value END) AS parent_net_profit
  FROM income_statement GROUP BY ticker, fiscal_year
), b AS (
  SELECT ticker, fiscal_year,
    MAX(CASE WHEN line_item='total_assets' THEN value END) AS assets,
    MAX(CASE WHEN line_item='total_equity' THEN value END) AS equity,
    MAX(CASE WHEN line_item='parent_equity' THEN value END) AS parent_equity,
    MAX(CASE WHEN line_item='total_liabilities' THEN value END) AS liabilities,
    MAX(CASE WHEN line_item='total_current_assets' THEN value END) AS current_assets,
    MAX(CASE WHEN line_item='total_current_liabilities' THEN value END) AS current_liabilities,
    MAX(CASE WHEN line_item='accounts_receivable' THEN value END) AS accounts_receivable,
    MAX(CASE WHEN line_item='accounts_payable' THEN value END) AS accounts_payable
  FROM balance_sheet GROUP BY ticker, fiscal_year
), c AS (
  SELECT ticker, fiscal_year,
    MAX(CASE WHEN line_item='cfo' THEN value END) AS cfo,
    MAX(CASE WHEN line_item='cfi' THEN value END) AS cfi,
    MAX(CASE WHEN line_item='cff' THEN value END) AS cff,
    MAX(CASE WHEN line_item='ppe_cip_property_purchases' THEN value END) AS ppe_cip_cash_outflow,
    MAX(CASE WHEN line_item='intangible_purchases' THEN value END) AS intangible_cash_outflow,
    MAX(CASE WHEN line_item='land_use_rights_purchases' THEN value END) AS land_cash_flow
  FROM cash_flow_statement GROUP BY ticker, fiscal_year
), joined AS (
 SELECT i.*, b.assets, b.equity, b.parent_equity, b.liabilities,
        b.current_assets,b.current_liabilities,b.accounts_receivable,b.accounts_payable,
        c.cfo,c.cfi,c.cff,c.ppe_cip_cash_outflow,c.intangible_cash_outflow,c.land_cash_flow
 FROM i JOIN b USING(ticker,fiscal_year) JOIN c USING(ticker,fiscal_year)
)
SELECT *, 
       1.0 * revenue / NULLIF(LAG(revenue) OVER(PARTITION BY ticker ORDER BY fiscal_year),0)-1 AS revenue_yoy,
       1.0*gross_profit/NULLIF(revenue,0) AS gross_margin,
       1.0*net_profit/NULLIF(revenue,0) AS net_margin,
       1.0*cfo/NULLIF(net_profit,0) AS cash_conversion,
       1.0*current_assets/NULLIF(current_liabilities,0) AS current_ratio,
       1.0*liabilities/NULLIF(assets,0) AS liability_asset_ratio,
       2.0*parent_net_profit/NULLIF(parent_equity+LAG(parent_equity) OVER(PARTITION BY ticker ORDER BY fiscal_year),0) AS parent_roe_avg_equity,
       cfo+ppe_cip_cash_outflow AS cfo_less_ppe_cip_proxy,
       cfo+ppe_cip_cash_outflow+intangible_cash_outflow+land_cash_flow AS cfo_less_broad_asset_purchase_proxy
FROM joined;

