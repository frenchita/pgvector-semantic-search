import argparse
import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

UPSERT_SQL = """
INSERT INTO documents (id, title, body, embedding)
VALUES (%s, %s, %s, %s::vector)
ON CONFLICT (id) DO UPDATE SET
    title = EXCLUDED.title,
    body = EXCLUDED.body,
    embedding = EXCLUDED.embedding
"""

SEMANTIC_SQL = """
SELECT title, embedding <=> %s::vector AS distance
FROM documents
ORDER BY distance, id
LIMIT 3
"""

KEYWORD_SQL = """
WITH query AS (SELECT plainto_tsquery('spanish', %s) AS terms)
SELECT title, ts_rank(search_text, terms) AS rank
FROM documents CROSS JOIN query
WHERE search_text @@ terms
ORDER BY rank DESC, id
LIMIT 3
"""


def embed(model, texts):
    vectors = model.encode(texts, normalize_embeddings=True)
    return [json.dumps(vector.tolist(), allow_nan=False) for vector in vectors]


def connect():
    return psycopg.connect(
        host="127.0.0.1",
        port=os.getenv("PG_PORT", "5433"),
        dbname="search_demo",
        user="search_app",
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=5,
    )


def seed(model):
    documents = json.loads((ROOT / "documents.json").read_text(encoding="utf-8"))
    texts = [f"{doc['title']}\n{doc['body']}" for doc in documents]
    rows = [
        (doc["id"], doc["title"], doc["body"], vector)
        for doc, vector in zip(documents, embed(model, texts), strict=True)
    ]
    with connect() as conn, conn.cursor() as cursor:
        cursor.execute("CREATE EXTENSION IF NOT EXISTS vector")
        cursor.execute((ROOT / "schema.sql").read_text(encoding="utf-8"))
        cursor.executemany(UPSERT_SQL, rows)
    print(f"Loaded {len(rows)} documents.")


def print_results(label, rows):
    print(f"{label} (top 3): {len(rows)}")
    for position, (title, _) in enumerate(rows, start=1):
        print(f"{position}. {title}")


def search(model, query):
    vector = embed(model, [query])[0]
    with connect() as conn:
        semantic = conn.execute(SEMANTIC_SQL, (vector,)).fetchall()
        keywords = conn.execute(KEYWORD_SQL, (query,)).fetchall()
    print_results("SEMANTIC", semantic)
    print_results("KEYWORDS", keywords)


def main():
    parser = argparse.ArgumentParser(description="Compare semantic and keyword search.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("seed", help="Create the schema and load the example documents.")
    search_parser = commands.add_parser("search", help="Run both searches on the same query.")
    search_parser.add_argument("query")
    args = parser.parse_args()
    if args.command == "search" and not args.query.strip():
        parser.error("query must not be empty")

    load_dotenv(ROOT / ".env")
    if not os.getenv("POSTGRES_PASSWORD"):
        parser.error("Set POSTGRES_PASSWORD in .env (see .env.example).")
    model = SentenceTransformer(MODEL_NAME, device="cpu")
    if args.command == "seed":
        seed(model)
    else:
        search(model, args.query)


if __name__ == "__main__":
    main()
