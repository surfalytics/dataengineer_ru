{{
  config(
    materialized = 'incremental',
    unique_key = 'event_id',
    incremental_strategy = 'delete+insert'
  )
}}

{% if is_incremental() %}
  {% if execute %}
    {% set query %}
      select max(updated_at) from {{ this }}
    {% endset %}
    {% set max_updated_at = run_query(query).columns[0][0] %}
  {% endif %}
{% endif %}

select event_id, amount, updated_at
from {{ source('raw', 'events') }}
{% if is_incremental() %}
  where updated_at >= '{{ var("backfill_date", max_updated_at) }}'
{% endif %}
