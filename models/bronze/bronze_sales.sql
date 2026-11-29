SELECT
 * 
FROM
{{ source('analytics', 'fact_sales') }}