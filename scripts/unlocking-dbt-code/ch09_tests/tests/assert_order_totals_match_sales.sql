{{ config(error_if='>10') }}

select
    (select sum(revenue) from {{ ref('order_totals') }}) as totals_revenue,
    (select sum(price) from {{ ref('stg_sales') }}) as sales_revenue
where totals_revenue <> sales_revenue
