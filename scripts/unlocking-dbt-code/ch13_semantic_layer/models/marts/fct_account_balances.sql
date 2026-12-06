-- Снимок остатка на конец месяца: так суммировать по времени нельзя
select
    account_id,
    cast(balance_date as date) as balance_date,
    balance
from (values
    (1, '2024-01-31', 1000), (1, '2024-02-29', 1200), (1, '2024-03-31', 900),
    (2, '2024-01-31', 500),  (2, '2024-02-29', 450),  (2, '2024-03-31', 700)
) t(account_id, balance_date, balance)
