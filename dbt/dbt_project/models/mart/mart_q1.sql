with system_proposed AS (
    SELECT DISTINCT invoice_id
    FROM {{ref('stg_active_transaction_matches')}}
    WHERE expert_type = 'system'
)
SELECT
    COUNT(*) * 100.0 / (SELECT COUNT(*) FROM {{ref('stg_invoices')}}) AS pct_system_proposed
FROM system_proposed