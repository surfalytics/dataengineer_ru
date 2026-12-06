{% set columns = adapter.get_columns_in_relation(ref('fct_orders')) %}
{% set names = [] %}
{% for column in columns %}
  {% do names.append(column.column) %}
{% endfor %}
columns: {{ names | join(', ') }}
target: {{ target.profile_name }} / {{ target.name }} / {{ target.schema }} / {{ target.type }} / {{ target.threads }}
var: {{ var('raw_db') }}
env_var: {{ env_var('DBT_RAW_DB') }}
