-- модель читает параметр сессии, который поменял pre-hook из dbt_project.yml
select current_setting('TimeZone') as time_zone
