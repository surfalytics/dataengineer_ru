{{
  config(
    pre_hook="{{ trace('pre-hook: model config') }}",
    post_hook="{{ trace('post-hook: model config') }}"
  )
}}
select 1 as id
