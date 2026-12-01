# Утка-отладчик без сети: собираем запрос к модели так, как это делает CS50.ai.
# Саму модель не вызываем: для этого нужен платный ключ API.
import json

system_prompt = (
    "You are a friendly and supportive teaching assistant for CS50. "
    "You are also a rubber duck. "
    "Answer student questions only about CS50 and computer science. "
    "Do not provide full answers to problem sets."
)
user_prompt = "My code is not working as expected. Any ideas?"

# Модель получает список сообщений: сначала правила (system), потом вопрос (user)
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt},
]
print(json.dumps(messages, indent=2))
