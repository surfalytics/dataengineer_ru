import ast
import json
import yaml

CONTRACT = yaml.safe_load("""
asset: signup_events
owner: team-growth
event: signup
fields: [first_name, last_name, plan]
notify:
  data_developer: "olga"
  business: "#growth-analytics"
""")

MAIN = '''
def track_signup(user, log):
    log({"event": "signup", "first_name": user.first, "last_name": user.last, "plan": user.plan})
'''
BRANCH = '''
def track_signup(user, log):
    log({"event": "signup", "full_name": user.full, "plan": user.plan})
'''


def logged_fields(source):
    """Статический анализ: ищем в коде словари с ключом "event" и собираем их поля."""
    events = {}
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Dict):
            keys = [k.value for k in node.keys if isinstance(k, ast.Constant)]
            if "event" in keys:
                name = node.values[keys.index("event")].value
                events[name] = [k for k in keys if k != "event"]
    return events


before, after = logged_fields(MAIN), logged_fields(BRANCH)
print("main:  ", before)
print("branch:", after)

event = CONTRACT["event"]
lost = [f for f in CONTRACT["fields"] if f not in after.get(event, [])]
if lost:
    # Alert по схеме «5 W и 1 H»: кто, что, когда, где, зачем, как
    alert = {
        "who": CONTRACT["notify"]["data_developer"],
        "what": f"в событии {event} пропали поля {lost}; asset {CONTRACT['asset']}",
        "when": "при коммите в ветку pull request",
        "where": ["PR comment", CONTRACT["notify"]["business"]],
        "why": f"контракт {CONTRACT['asset']} (владелец {CONTRACT['owner']}) обещает эти поля",
        "how": "верните поля или согласуйте новую версию контракта до merge",
    }
    print("VIOLATION: merge заблокирован")
    print(json.dumps(alert, ensure_ascii=False, indent=2))
