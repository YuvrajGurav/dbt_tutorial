{{ config(materialized='view') }}

SELECT
 * 
FROM
{{ source('analytics', 'dim_customer') }}