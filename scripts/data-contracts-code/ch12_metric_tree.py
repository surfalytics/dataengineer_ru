import yaml

# Минимальное дерево метрик (MVMT) для примера с цепочкой поставок.
# Конструкция наша: идея из рис. 12-3 книги, но без полного набора узлов.
TREE = yaml.safe_load("""
metric: total_supply_chain_cost
north_star: true
owner: logistics-ops
children:
  - metric: inventory_costs
    owner: logistics-ops
    children:
      - metric: item_purchased_quantity
        owner: logistics-ops
        data_product: logistics_cost_ledger_report
        contract: true
  - metric: logistics_costs
    owner: logistics-ops
    children:
      - metric: delivered_on_time_pct
        owner: logistics-ops
  - metric: manufacturing_costs
    owner: factory-ops
    children:
      - metric: scheduled_staff
        owner: logistics-ops
        data_product: logistics_cost_ledger_report
        contract: true
""")

MAX_DEPTH = 4       # «минимум»: не больше четырёх уровней
MAX_FIRST_LAYER = 3  # не больше трёх ключевых результатов под North Star


def walk(node, depth=1, path=()):
    """Обходит дерево и отдаёт (узел, глубина, путь от North Star)."""
    path = path + (node["metric"],)
    yield node, depth, path
    for child in node.get("children", []):
        yield from walk(child, depth + 1, path)


def check_tree(tree):
    problems = []
    if not tree.get("north_star"):
        problems.append("корень не помечен как North Star")
    if len(tree.get("children", [])) > MAX_FIRST_LAYER:
        problems.append(f"под North Star больше {MAX_FIRST_LAYER} веток")
    protected = []
    for node, depth, path in walk(tree):
        if "owner" not in node:
            problems.append(f"у метрики {node['metric']} нет владельца")
        if depth > MAX_DEPTH:
            problems.append(f"метрика {node['metric']} глубже {MAX_DEPTH} уровней")
        if node.get("contract"):
            protected.append((node["data_product"], " -> ".join(path)))
    if not protected:
        problems.append("ни одна ветка не доходит до data product с контрактом")
    return problems, protected


problems, protected = check_tree(TREE)
for node, depth, _ in walk(TREE):
    mark = "  [контракт: " + node["data_product"] + "]" if node.get("contract") else ""
    print("  " * (depth - 1) + node["metric"] + mark)
print("---")
for product, path in protected:
    print(f"{product}: {path}")
print("проблем:", len(problems))

# Ломаем дерево: пятый уровень и метрика без владельца
bad = yaml.safe_load(yaml.safe_dump(TREE))
leaf = bad["children"][1]["children"][0]
leaf["children"] = [{"metric": "m5", "children": [{"metric": "m6", "owner": "x"}]}]
print("--- сломанное дерево")
for p in check_tree(bad)[0]:
    print("-", p)
