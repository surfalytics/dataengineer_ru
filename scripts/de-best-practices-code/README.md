# Код конспекта Data Engineering Best Practices

## Запуск

Python 3.12, DuckDB 1.4.3 и pandas 3.1.2. Команды — из корня репозитория.

```sh
uv venv --python 3.12 scripts/de-best-practices-code/.venv
uv pip install --python scripts/de-best-practices-code/.venv/bin/python -r scripts/de-best-practices-code/requirements.txt
scripts/de-best-practices-code/.venv/bin/python -I scripts/de-best-practices-code/chNN_<имя>.py
```

## Статус примеров

| Глава | Пример | Файл | Статус |
|---|---|---|---|
| 1 | Кода в главе нет (только пример поля customer_value в тексте) | — | не нужен |
| 2 | В главе нет кода (SQL, Python, конфигурации) | — | ok: нечего запускать |
| 3 | В главе нет кода и SQL | — | ok: код не нужен |
| 4 | Профилирование поставки POS и `data lens` над неизменяемым `raw` (своя иллюстрация, в книге кода нет) | ch04_profiling_and_lens.py | ok |
| 5 | Набор данных проходит зоны raw -> bronze -> silver -> gold -> consumption, lineage и CDC (в книге кода нет, пример наш) | ch05_zones.py | ok |
| 6 | В главе нет кода (SQL, Python, shell). Только схемы и списки инструментов | — | ok: кода нет |
| 7 | В главе нет кода (только списки, ссылки на инструменты и схемы) | — | нет кода |
| 8 | — | — | нет кода |
| 9 | В главе нет кода | — | ok (нечего запускать) |
| 10 | Мини-фреймворк тестов данных: все тесты, тяжесть провалов, вердикт | ch10_test_runner.py | ok (same x6) |
| 10 | `## Практика в DuckDB`: профиль, тесты, вердикт, карантин, дрейф тест-данных | блоки SQL на странице | ok |
| 11 | Data probe и circuit breaker на DuckDB | ch11_data_probe.py | ok |
| 11 | Fail-fast, конечный автомат, DbC через assert | ch11_error_states.py | ok |
| 11 | Псевдокод try/catch из книги | (на странице, переписан на Python в ch11_error_states.py) | ok |
| 12 | В главе нет кода (только JSON/HTTP-коды в тексте) | — | нет кода |
| 13 | Нет кода в главе | — | ok (кода в оригинале нет, практика DuckDB не добавлена) |
| 14 | Код в главе отсутствует (облачные ссылки и списки продуктов) | — | нет кода: не запускается не нужно |
| 15 | count distinct и median нельзя складывать по группам | ch15_measures.py | ok |
| 15 | пересчёт или release set, ±4%, кого уведомить по lineage | ch15_restatement.py | ok |
| 15 | память ноутбука: int8, float32, category | ch15_notebook_memory.py | ok |
| 15 | SQL: конверсия, остатки, сравнение релизов (практика на странице) | блоки `sql` на странице | ok |
| 15 | Фрагменты книги (SUM(AGGR(MAX(Value),Month)), IPython.display) | — | не запускается: синтаксис Qlik/DAX и Jupyter, в книге только упомянуты |
| 16 | Порог решения: precision, recall, F1 (свой пример, в книге кода нет) | ch16_threshold_metrics.py | ok |
| 16 | Smoke test на нулях, больших, малых и пустых входах (свой) | ch16_smoke_test.py | ok |
| 16 | A/A-тест: шум и сравнение A и B (свой) | ch16_ab_noise.py | ok |
| 17 | В главе нет кода | — | нет кода |
| 18 | В книге нет кода. Наш пример: скользящие окна Dataminr | ch18_sliding_windows.py | ok |

### Заметки по главам

- Глава 8: Глава 8: код в книге нет, своего кода не добавляли (глава про практики и процессы, без SQL).
