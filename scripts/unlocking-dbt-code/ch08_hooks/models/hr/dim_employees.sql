{{
  config(
    post_hook=[
      "comment on column {{ this }}.full_name is 'PII: скрывать от Analytics'",
      "comment on column {{ this }}.social_security_number is 'PII: скрывать от Analytics'",
      "comment on column {{ this }}.date_of_birth is 'PII: скрывать от Analytics'"
    ]
  )
}}
select * from (values
    (1, 'Анна Иванова', '111-22-3333', date '1990-04-12', 'Data'),
    (2, 'Борис Смирнов', '222-33-4444', date '1985-09-30', 'Finance')
) t(employee_id, full_name, social_security_number, date_of_birth, department)
