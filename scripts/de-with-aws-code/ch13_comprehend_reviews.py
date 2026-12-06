"""Глава 13: Lambda для SQS и Comprehend, локальная версия. Без AWS."""
import json


class FakeComprehend:
    """Учебная замена клиента boto3 `comprehend`. Это словари слов, а не ML-модель."""

    POSITIVE = {"impressed", "beautiful", "amazing", "delicious"}
    NEGATIVE = {"dirty", "rude", "terrible", "noisy"}
    KNOWN = {"Kensington Hotel": "ORGANIZATION", "Cape Town": "LOCATION",
             "Elizabeth's Kitchen": "ORGANIZATION"}

    def detect_sentiment(self, Text, LanguageCode):
        words = {w.strip(".,!").lower() for w in Text.split()}
        pos, neg = len(words & self.POSITIVE), len(words & self.NEGATIVE)
        label = "MIXED" if pos and neg else "POSITIVE" if pos else "NEGATIVE" if neg else "NEUTRAL"
        total = max(pos + neg, 1)
        score = {"Positive": pos / total, "Negative": neg / total}
        return {"Sentiment": label,
                "SentimentScore": {k: round(v, 2) for k, v in score.items()}}

    def detect_entities(self, Text, LanguageCode):
        found = [(Text.index(name), name, kind) for name, kind in self.KNOWN.items() if name in Text]
        return {"Entities": [{"Text": n, "Type": k} for _, n, k in sorted(found)]}


def route(sentiment):
    """Что делать дальше. В книге это шаг Step Functions."""
    return {"NEGATIVE": "служба поддержки", "MIXED": "менеджер"}.get(sentiment, "ничего")


def make_handler(comprehend):
    def lambda_handler(event, context):
        results = []
        for record in event["Records"]:
            payload = record["body"]
            sentiment = comprehend.detect_sentiment(Text=payload, LanguageCode="en")
            entities = comprehend.detect_entities(Text=payload, LanguageCode="en")
            print("SENTIMENT:", sentiment["Sentiment"], json.dumps(sentiment["SentimentScore"]))
            for e in entities["Entities"]:
                print(f"ENTITY: {e['Text']}, ENTITY TYPE: {e['Type']}")
            print("ДАЛЬШЕ:", route(sentiment["Sentiment"]))
            results.append(sentiment["Sentiment"])
        return results
    return lambda_handler


# Тестовое событие SQS: у каждой записи есть поле body с текстом отзыва.
event = {"Records": [
    {"messageId": "1", "body": "I stayed at the Kensington Hotel in Cape Town and was very impressed. "
                               "The service is amazing. Try Elizabeth's Kitchen for delicious cakes."},
    {"messageId": "2", "body": "The room was dirty and the staff were rude."},
]}

handler = make_handler(FakeComprehend())
print(handler(event, None))
