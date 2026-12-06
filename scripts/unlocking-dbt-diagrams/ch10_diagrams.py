#!/usr/bin/env python3
"""Chapter 10 (documentation) diagrams. Usage: ch10_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# Main idea (Fig 10-17..10-20 and the text): what dbt docs generate reads and produces
D["ch10-docs-generate"] = dict(items=[
    N("yml", "YAML-файлы:\nописания, meta,\nтеги", 0, 0, "y", 260, 110),
    N("md", "Markdown-файлы:\ndoc blocks, assets\n(картинки)", 0, 170, "p", 260, 110),
    N("wh", "Проект и хранилище:\nSQL моделей, колонки,\nтипы данных", 0, 340, "db", 260, 110),
    N("cmd", "dbt docs generate", 400, 170, "pu", 260, 110),
    N("man", "manifest.json:\nкарта проекта", 800, 0, "g", 260, 110),
    N("cat", "catalog.json:\nколонки и типы\nиз хранилища", 800, 170, "g", 260, 110),
    N("site", "Статический сайт\nв target/:\nindex.html", 800, 340, "g", 260, 110),
    N("catalog", "dbt Catalog\n(dbt Platform):\nпоиск, lineage, тесты", 1200, 80, "pu", 280, 120),
    N("serve", "dbt docs serve\nлибо хостинг:\nS3, Netlify", 1200, 340, "y", 280, 110),
], edges=[E("yml", "cmd"), E("md", "cmd"), E("wh", "cmd"),
          E("cmd", "man"), E("cmd", "cat"), E("cmd", "site"),
          E("man", "catalog"), E("cat", "catalog"), E("site", "serve")])

# Section "Doc Blocks" (Fig 10-12, 10-13): write once, use in many places
D["ch10-doc-blocks"] = dict(items=[
    N("docs", "docs.md:\n{% docs order_status %}\nтаблица статусов\n{% enddocs %}", 0, 115, "p", 300, 130),
    N("src", "sources.yml:\ndescription:\n'{{ doc(\"order_status\") }}'", 460, 0, "y", 320, 110),
    N("mdl", "schema.yml:\ndescription:\n'{{ doc(\"order_status\") }}'", 460, 230, "y", 320, 110),
    N("out", "Документация:\nтекст подставлен\nв оба места", 940, 115, "g", 280, 130),
    T("Короткое и без форматирования: прямо в YAML. Длинное или с Markdown: doc block", 0, 400, 16, "#1971c2"),
], edges=[E("docs", "src"), E("docs", "mdl"), E("src", "out"), E("mdl", "out")])

# Section "Generating Docs" + "dbt Catalog" (Fig 10-8, 10-17..10-20): where docs come from in the dbt Platform
D["ch10-catalog-setup"] = dict(items=[
    N("dev", "Studio IDE:\ndbt docs generate", 0, 0, "n", 260, 100),
    N("personal", "Значок книги:\nличный просмотр,\nдругие не видят", 400, 0, "n", 280, 100),
    N("pjob", "Deployment job\nв production:\nGenerate docs on run", 0, 190, "pu", 260, 110),
    N("pset", "Настройки проекта:\nэтот job — источник\nartifacts для docs", 400, 190, "y", 280, 110),
    N("pcat", "dbt Catalog:\nвид production", 840, 190, "g", 260, 110),
    N("sjob", "Job в среде staging\nс ролью staging,\nс генерацией docs", 0, 380, "pu", 260, 110),
    N("scat", "dbt Catalog:\nвид staging", 840, 380, "g", 260, 110),
    N("reader", "Смотреть docs\nможно только с аккаунтом\n(reader-лицензия дешевле)", 1240, 190, "r", 300, 110),
], edges=[E("dev", "personal"), E("pjob", "pset"), E("pset", "pcat"), E("sjob", "scat"), E("pcat", "reader")])

# Section "Maintaining Documentation": five habits as a loop
D["ch10-docs-cycle"] = dict(items=[
    N("pr", "Изменили модель:\nописание, meta и тесты\nв том же pull request", 0, 0, "y", 280, 120),
    N("rev", "Code review:\nчек-лист и проверки\nв CI", 440, 0, "pu", 280, 120),
    N("gen", "Merge и\ndbt docs generate:\nдокументация обновлена", 880, 0, "g", 280, 120),
    N("aud", "Регулярный аудит:\nпокрытие описаниями,\nпадающие тесты", 880, 250, "p", 280, 120),
    N("own", "Владелец модели\nзакрывает пробелы", 440, 250, "y", 280, 120),
    T("Стандарты: что описывать, какие meta-поля обязательны, как коротко и подробно", 0, 430, 16, "#1971c2"),
], edges=[E("pr", "rev"), E("rev", "gen"), E("gen", "aud"), E("aud", "own"), E("own", "pr")])

if __name__ == "__main__":
    run_all(D)
