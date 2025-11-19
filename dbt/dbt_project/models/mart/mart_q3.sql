WITH reconciled_invoices AS (
    SELECT DISTINCT invoice_id
    FROM {{ref('stg_active_transaction_matches')}}
    WHERE expert_opinion = 'approved'
),
who_reconciled AS (
    SELECT
        i.invoice_id,
        i.company_id,
        i.company_name,
        CASE
            WHEN EXISTS (
                SELECT 1 FROM {{ref('stg_active_transaction_matches')}} am
                WHERE am.invoice_id = i.invoice_id
                  AND am.expert_type = 'user'
                  AND am.expert_opinion = 'approved'
            ) THEN 'user'
            ELSE 'system'
        END AS reconciled_by
    FROM {{ref('stg_invoices')}} i
    JOIN reconciled_invoices ri
      ON i.invoice_id = ri.invoice_id
),
aggregated AS (
    SELECT
        company_name,
        COUNT(*) AS reconciled_count,
        SUM(CASE WHEN reconciled_by = 'system' THEN 1 ELSE 0 END) AS system_count,
        SUM(CASE WHEN reconciled_by = 'user' THEN 1 ELSE 0 END) AS user_count
    FROM who_reconciled
    GROUP BY company_name
)
SELECT
    company_name,
    reconciled_count,
    system_count * 100.0 / reconciled_count AS pct_system,
    user_count * 100.0 / reconciled_count AS pct_user
FROM aggregated
ORDER BY reconciled_count DESC
LIMIT 5