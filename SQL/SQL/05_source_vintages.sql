-- Inspect original values and availability; never assume the default view is historical point-in-time.
SELECT ticker,period_end,statement,metric,raw_metric,value,unit,currency,period_type,
       disclosed_on,source_update_on,available_on,source_url,scope,source_record_json
FROM financial_facts
ORDER BY ticker,period_end,statement,metric,available_on;
