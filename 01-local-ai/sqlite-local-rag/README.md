# SQLite retrieval for local RAG

Use Python 3.10+ in a virtual environment. Install NumPy once, then run offline.

```sh
python3 -m pip install -r requirements.txt
python3 rag.py ingest README.md
python3 rag.py query "embeddings" --limit 2
```

Ingest splits UTF-8 files into 160-word passages and fits local TF-IDF + SVD embeddings
with up to 64 dimensions. Re-ingesting the same path replaces its passages and refits the
index in one transaction. SQLite stores the text, vectors and projection in `rag.sqlite3`.
Use `--db PATH` before the subcommand for a different corpus. Keep the database private.

Query returns cosine-ranked passages with source and chunk number for use as context.
There is no model download or answer generation. Unseen terms have no representation.
Use a small corpus as the document-term matrix is held in memory.
