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
    MAX(CASE WHEN line_item='net_interest_income' THEN value END) AS net_interest_income,
    MAX(CASE WHEN line_item='net_fee_commission_income' THEN value END) AS net_fee_commission_income,
    MAX(CASE WHEN line_item='business_admin_expense' THEN value END) AS business_admin_expense,
    MAX(CASE WHEN line_item='operating_expense' THEN value END) AS operating_expense,
    MAX(CASE WHEN line_item='pre_impairment_operating_profit' THEN value END) AS pre_impairment_operating_profit,
    MAX(CASE WHEN line_item='asset_impairment_loss' THEN value END) AS asset_impairment_loss,
    MAX(CASE WHEN line_item='credit_impairment_loss' THEN value END) AS credit_impairment_loss,
    MAX(CASE WHEN line_item='other_asset_impairment_loss' THEN value END) AS other_asset_impairment_loss,
    MAX(CASE WHEN line_item='operating_profit' THEN value END) AS operating_profit,
    MAX(CASE WHEN line_item='profit_before_tax' THEN value END) AS profit_before_tax,
    MAX(CASE WHEN line_item='net_profit' THEN value END) AS net_profit,
    MAX(CASE WHEN line_item='parent_net_profit' THEN value END) AS parent_net_profit
  FROM income_statement WHERE section='income' GROUP BY ticker, fiscal_year
), b AS (
  SELECT ticker, fiscal_year,
    MAX(CASE WHEN section='assets' AND line_item='total_assets' THEN value END) AS total_assets,
    MAX(CASE WHEN section='assets' AND line_item='loans_and_advances_to_customers' THEN value END) AS net_loans,
    MAX(CASE WHEN section='liabilities' AND line_item='customer_deposits' THEN value END) AS customer_deposits,
    MAX(CASE WHEN section='liabilities' AND line_item='total_liabilities' THEN value END) AS total_liabilities,
    MAX(CASE WHEN section='equity' AND line_item='total_equity' THEN value END) AS total_equity
  FROM balance_sheet GROUP BY ticker, fiscal_year
), c AS (
  SELECT ticker, fiscal_year,
    MAX(CASE WHEN line_item='cfo' THEN value END) AS cfo,
    MAX(CASE WHEN line_item='cfi' THEN value END) AS cfi,
    MAX(CASE WHEN line_item='cff' THEN value END) AS cff,
    MAX(CASE WHEN line_item='cash_ending' THEN value END) AS cash_ending
  FROM cash_flow_statement GROUP BY ticker, fiscal_year
), joined AS (
  SELECT i.*, b.total_assets,b.net_loans,b.customer_deposits,b.total_liabilities,b.total_equity,
    c.cfo,c.cfi,c.cff,c.cash_ending,
    CASE WHEN i.fiscal_year < 2020 THEN 'bank_only' ELSE 'consolidated_group' END AS entity_scope,
    CASE WHEN i.asset_impairment_loss IS NOT NULL THEN i.asset_impairment_loss
         WHEN i.credit_impairment_loss IS NOT NULL AND i.other_asset_impairment_loss IS NOT NULL
         THEN i.credit_impairment_loss+i.other_asset_impairment_loss
         ELSE NULL END AS all_impairment_losses
  FROM i JOIN b USING(ticker,fiscal_year) JOIN c USING(ticker,fiscal_year)
)
SELECT *,
  CASE WHEN LAG(entity_scope) OVER(PARTITION BY ticker ORDER BY fiscal_year)=entity_scope
       THEN 1.0*revenue/NULLIF(LAG(revenue) OVER(PARTITION BY ticker ORDER BY fiscal_year),0)-1
       END AS revenue_yoy_same_scope,
  1.0*net_interest_income/NULLIF(revenue,0) AS net_interest_income_share,
  1.0*net_fee_commission_income/NULLIF(revenue,0) AS net_fee_income_share,
  -1.0*business_admin_expense/NULLIF(revenue,0) AS cost_to_income_ratio,
  -1.0*operating_expense/NULLIF(revenue,0) AS operating_expense_ratio_before_impairment,
  1.0*pre_impairment_operating_profit/NULLIF(revenue,0) AS pre_impairment_margin,
  -1.0*all_impairment_losses/NULLIF(revenue,0) AS impairment_to_revenue_ratio,
  1.0*operating_profit/NULLIF(revenue,0) AS operating_profit_margin,
  1.0*profit_before_tax/NULLIF(revenue,0) AS pretax_margin,
  1.0*net_profit/NULLIF(revenue,0) AS net_profit_margin,
  1.0*cfo/NULLIF(revenue,0) AS cash_flow_margin_descriptive,
  1.0*net_loans/NULLIF(customer_deposits,0) AS accounting_net_loan_to_deposit_ratio,
  1.0*total_liabilities/NULLIF(total_assets,0) AS liability_asset_ratio,
  CASE WHEN LAG(entity_scope) OVER(PARTITION BY ticker ORDER BY fiscal_year)=entity_scope
       THEN 2.0*net_profit/NULLIF(total_assets+LAG(total_assets) OVER(PARTITION BY ticker ORDER BY fiscal_year),0)
       END AS two_point_average_asset_return,
  CASE WHEN LAG(entity_scope) OVER(PARTITION BY ticker ORDER BY fiscal_year)=entity_scope
       THEN 2.0*net_profit/NULLIF(total_equity+LAG(total_equity) OVER(PARTITION BY ticker ORDER BY fiscal_year),0)
       END AS two_point_average_total_equity_return
FROM joined;

