WITH ranked_matches AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY invoice_id, transaction_id
            ORDER BY created_at DESC
        ) AS rn
    FROM {{source("dev", "raw_invoice_transaction_matches")}}
)

SELECT *
FROM ranked_matches
WHERE rn = 1
