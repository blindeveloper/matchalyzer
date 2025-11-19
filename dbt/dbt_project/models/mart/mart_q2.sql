WITH invoices_with_rejection AS (
    SELECT DISTINCT invoice_id
    FROM {{ref('stg_active_transaction_matches')}}
    WHERE expert_type = 'user'
      AND expert_opinion = 'rejected'
)
SELECT 
   i.currency,
   SUM(CAST(i.totalAmount AS DECIMAL)) AS total_amount_rejected_invoices
FROM {{ref('stg_invoices')}} i
JOIN invoices_with_rejection r
   ON i.invoice_id = r.invoice_id
GROUP BY i.currency
