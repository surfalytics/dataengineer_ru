"""Глава 10: решение задания 3."""
import hashlib

def agent_for(user_id, share=0.10):
    """Один и тот же пользователь всегда попадает к одному и тому же агенту."""
    digest = hashlib.md5(user_id.encode()).hexdigest()
    bucket = int(digest[:8], 16) / 0xFFFFFFFF  # число от 0 до 1
    return "новый" if bucket < share else "старый"


users = [f"user-{i}" for i in range(1000)]
print("повтор даёт тот же ответ:", all(agent_for(u) == agent_for(u) for u in users))
print("доля нового агента:", sum(agent_for(u) == "новый" for u in users) / len(users))
