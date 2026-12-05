"""Fusion bus StreamKit в миниатюре: контракт, дедупликация, окно прихода, null вместо ожидания."""
import re

WINDOW_MS = 5000          # сколько ждём недостающие modalities
REQUIRED = ["timestamp", "sentiment_score", "urgency", "topic_id"]


def validate(feat):
    """Проверка по схеме VoiceSentiment: обязательные поля, диапазоны, шаблон topic_id."""
    for f in REQUIRED:
        if f not in feat:
            return f"нет поля {f}"
    if not -1.0 <= feat["sentiment_score"] <= 1.0:
        return "sentiment_score вне [-1, 1]"
    if not 0.0 <= feat["urgency"] <= 1.0:
        return "urgency вне [0, 1]"
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", feat["topic_id"]):
        return "topic_id не подходит под шаблон"
    return None


# Входящие события: (время прихода в мс, сессия, modality, версия схемы, признаки)
EVENTS = [
    (0,    "s1", "voice",  3, dict(timestamp=0, sentiment_score=0.34, urgency=0.78, topic_id="billing")),
    (40,   "s1", "voice",  3, dict(timestamp=0, sentiment_score=0.34, urgency=0.78, topic_id="billing")),  # повтор после retry
    (3200, "s1", "screen", 3, dict(error_text="E-402")),
    (10,   "s2", "voice",  3, dict(timestamp=0, sentiment_score=1.5, urgency=0.2, topic_id="billing")),    # плохой score
    (20,   "s2", "voice",  3, dict(timestamp=5, sentiment_score=0.1, urgency=0.2, topic_id="billing escalation")),
    (100,  "s2", "voice",  3, dict(timestamp=9, sentiment_score=-0.2, urgency=0.4, topic_id="technical")),
    (50,   "s3", "voice",  2, dict(timestamp=0, sentiment_score=-0.6, urgency=0.9, topic_id="account")),   # старая версия v2
]


def adapter_v2_to_v3(feat):
    """Старая версия приходит без confidence: адаптер добавляет поле пустым."""
    return {**feat, "confidence": None}


seen, rejected, sessions = set(), [], {}
for t, sid, mod, ver, feat in sorted(EVENTS, key=lambda e: e[0]):
    key = (sid, feat.get("timestamp"), mod, ver)       # детерминированный ключ события
    if key in seen:
        print(f"{sid} t={t:>5} {mod}: дубль, отброшен по ключу")
        continue
    seen.add(key)
    if ver < 3:
        feat = adapter_v2_to_v3(feat)
    if mod == "voice" and (err := validate(feat)):
        rejected.append((sid, t, err))
        print(f"{sid} t={t:>5} {mod}: reject ({err})")
        continue
    s = sessions.setdefault(sid, {"first": t, "voice": None, "screen": None, "revisions": 0})
    if t - s["first"] > WINDOW_MS:
        continue                                        # окно закрыто, сессия запечатана
    s[mod] = feat
    s["revisions"] += 1
    print(f"{sid} t={t:>5} {mod}: принято, fused rev{s['revisions']} "
          f"voice={'есть' if s['voice'] else 'null'} screen={'есть' if s['screen'] else 'null'}")

print("--- окно закрылось, сессии запечатаны ---")
for sid, s in sorted(sessions.items()):
    nulls = [m for m in ("voice", "screen") if s[m] is None]
    print(f"{sid}: ревизий {s['revisions']}, null: {nulls or 'нет'}")
