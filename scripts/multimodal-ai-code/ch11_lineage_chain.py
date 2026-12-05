"""Цепочка lineage: каждое событие хранит хэш предыдущего. Правку истории видно сразу."""
import hashlib
import json


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()[:10]


def add(chain, stage, payload, **meta):
    prev = chain[-1]["hash"] if chain else "GENESIS"
    event = {"id": len(chain), "stage": stage, "data": sha(payload), "prev": prev, "meta": meta}
    event["hash"] = sha(json.dumps(event, sort_keys=True))
    chain.append(event)


def verify(chain):
    for i, e in enumerate(chain):
        body = {k: v for k, v in e.items() if k != "hash"}
        if sha(json.dumps(body, sort_keys=True)) != e["hash"]:
            return f"событие {i} изменено"
        if i and e["prev"] != chain[i - 1]["hash"]:
            return f"связь {i - 1} -> {i} разорвана"
    return "цепочка цела"


chain = []
add(chain, "ingestion", "rx: paracetamol 500mg", source="EHR")
add(chain, "security", "rx: [REDACTED]", step="phi_redaction")
add(chain, "inference", "match: none", model="tfidf-v1")
print("1.", verify(chain))

chain[1]["meta"]["step"] = "nothing"  # кто-то правит историю
print("2.", verify(chain))

chain[1]["meta"]["step"] = "phi_redaction"  # вернули как было
add(chain, "ingestion", "rx: paracetamol 650mg", source="EHR", revises=chain[0]["hash"])
print("3.", verify(chain), "| событий:", len(chain), "| исправление ссылается на", chain[3]["meta"]["revises"])
