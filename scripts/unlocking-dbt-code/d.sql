with given as (
    select * from (values (1, 50.0), (1, 20.0), (2, 30.0), (3, 29.99)) t(order_id, price)
),
actual as (
    select order_id,
           sum(price) as revenue,
           case when sum(price) >= 70 then 'large'
                when sum(price) >= 30 then 'medium'
                else 'small' end as size_band
    from given group by order_id
),
expected as (
    select * from (values (1, 70.0, 'large'), (2, 30.0, 'medium'), (3, 29.99, 'small'))
    t(order_id, revenue, size_band)
)
select 'лишние в actual' as diff, * from (select * from actual except select * from expected)
union all
select 'нет в actual', * from (select * from expected except select * from actual);
