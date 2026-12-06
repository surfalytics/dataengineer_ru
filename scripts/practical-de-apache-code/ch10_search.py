"""Глава 10: поиск по смыслу в Postgres с pgvector. Отзывы, embedding, оператор <=>, сравнение с ILIKE."""
import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

REVIEWS = [
    ("Anna", "The support agent was friendly and solved my problem in minutes."),
    ("Ben", "Great assistance from the staff, they answered every question patiently."),
    ("Carla", "Delivery took three weeks and nobody replied to my emails."),
    ("Dan", "The jacket is warm and fits perfectly. I love it."),
    ("Eva", "The package arrived with a broken screen and the box was damaged."),
    ("Femi", "Excellent quality for the price, I would buy it again."),
    ("Gus", "The checkout page crashed twice before my payment went through."),
    ("Hana", "Rude customer service. They refused to refund my order."),
    ("Ivan", "This blender is loud, but it crushes ice easily."),
    ("Jo", "Fast shipping and the item matched the photos exactly."),
    ("Liu", "Wonderful support team, they went out of their way to assist me."),
    ("Mia", "The return process was simple and the refund arrived in two days."),
]
PG = dict(host="localhost", port=5442, user="postgres", password="postgres", autocommit=True)

admin = psycopg.connect(dbname="postgres", **PG)
admin.execute("DROP DATABASE IF EXISTS ch10_py WITH (FORCE)")
admin.execute("CREATE DATABASE ch10_py")
con = psycopg.connect(dbname="ch10_py", **PG)
con.execute("CREATE EXTENSION vector")
register_vector(con)
con.execute("""CREATE TABLE reviews (review_id serial PRIMARY KEY, customer_name text,
               review text, review_embedding vector(384))""")
for name, text in REVIEWS:
    con.execute("INSERT INTO reviews (customer_name, review) VALUES (%s, %s)", (name, text))

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
rows = con.execute("SELECT review_id, review FROM reviews ORDER BY review_id").fetchall()
vectors = model.encode([text for _, text in rows])
for (review_id, _), vec in zip(rows, vectors):
    con.execute("UPDATE reviews SET review_embedding = %s WHERE review_id = %s", (vec, review_id))
print("размерность модели:", len(vectors[0]), "| отзывов:", len(rows))

def search(query, n=3):
    q = model.encode(query)
    sql = """SELECT customer_name, review, review_embedding <=> %s AS distance
             FROM reviews ORDER BY distance LIMIT %s"""
    for name, review, dist in con.execute(sql, (q, n)).fetchall():
        print(f"  {dist:.4f}  {name}: {review}")

for query in ["The customer service was very helpful and kind.", "my parcel got damaged"]:
    print("Запрос:", query)
    search(query)

hits = con.execute("SELECT count(*) FROM reviews WHERE review ILIKE '%helpful%'").fetchone()[0]
print("ILIKE '%helpful%' находит строк:", hits)

try:
    con.execute("INSERT INTO reviews (customer_name, review, review_embedding) VALUES ('x', 'x', '[1,2,3]')")
except psycopg.Error as e:
    print("Ошибка размерности:", str(e).splitlines()[0])

con.execute("CREATE INDEX reviews_hnsw ON reviews USING hnsw (review_embedding vector_cosine_ops)")
print(con.execute("SELECT indexdef FROM pg_indexes WHERE indexname = 'reviews_hnsw'").fetchone()[0])
