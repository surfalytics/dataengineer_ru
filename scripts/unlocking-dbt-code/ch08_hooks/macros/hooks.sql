{# Трассировка: каждый хук дописывает строку в hook_trace, так видно порядок #}
{% macro create_hook_trace() %}
    create or replace table {{ target.schema }}.hook_trace (n integer, label varchar)
{% endmacro %}

{% macro trace(label) %}
    insert into {{ target.schema }}.hook_trace
    select coalesce(max(n), 0) + 1, '{{ label }}' from {{ target.schema }}.hook_trace
{% endmacro %}

{# Таблица логов: on-run-start возвращает SQL, dbt его выполняет #}
{% macro create_logs_table(table_name) %}
    create table if not exists {{ target.database }}.{{ target.schema }}.{{ table_name }} (
        invocation_id string,
        node_unique_id string,
        node_type string,
        result_status string,
        started_at timestamp,
        completed_at timestamp
    )
{% endmacro %}

{# on-run-end: SQL выполняется внутри макроса через run_query, хуку ничего не возвращаем #}
{% macro insert_log_records(table_name) %}
    {% for result in results %}
        {% set query %}
            insert into {{ target.database }}.{{ target.schema }}.{{ table_name }}
            values (
                '{{ invocation_id }}',
                '{{ result.node.unique_id }}',
                '{{ result.node.resource_type }}',
                '{{ result.status }}',
                {% if result.timing | length > 1 %}
                '{{ result.timing[1].started_at }}',
                '{{ result.timing[1].completed_at }}'
                {% else %}
                null,
                null
                {% endif %}
            )
        {% endset %}
        {% do run_query(query) %}
    {% endfor %}
{% endmacro %}

{# Для dbt run-operation: копия таблицы модели в dev_<имя> #}
{% macro clone_to_dev(table_name) %}
    {% set sql %}
        create or replace table {{ target.schema }}.dev_{{ table_name }} as
        select * from {{ ref(table_name) }}
    {% endset %}
    {% do run_query(sql) %}
{% endmacro %}
