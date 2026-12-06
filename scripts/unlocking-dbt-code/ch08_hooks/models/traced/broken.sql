{{
  config(
    tags=['fails'],
    pre_hook={"sql": "{{ trace('pre-hook: broken, вне транзакции') }}", "transaction": False}
  )
}}
-- ошибка преобразования типа: модель упадёт
select cast('abc' as integer) as id
