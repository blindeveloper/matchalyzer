with source as (
    select 
        invoice_id,
        company_id,
        company_name,
        currency,
        totalAmount
    from {{source("dev", "raw_invoices")}}
)

select * from source