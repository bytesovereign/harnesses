"""Retrieve text passages from a small local corpus using latent semantic analysis."""

import argparse
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path

import numpy as np


def terms(text):
    return Counter(re.findall(r"\w+", text.casefold()))


def unit(vector):
    return vector / (np.linalg.norm(vector) or 1.0)


def ingest(db, files):
    db.execute(
        "CREATE TABLE IF NOT EXISTS passages (source TEXT, part INTEGER,"
        " body TEXT, embedding BLOB, PRIMARY KEY(source,part))"
    )
    db.execute("CREATE TABLE IF NOT EXISTS model (vocab TEXT, projection BLOB)")
    for path in files:
        words = path.read_text(encoding="utf-8").split()
        if not words:
            raise ValueError(f"empty document: {path}")
        db.execute("DELETE FROM passages WHERE source=?", (str(path),))
        for offset in range(0, len(words), 160):
            body = " ".join(words[offset : offset + 160])
            db.execute(
                "INSERT INTO passages VALUES(?,?,?,NULL)",
                (str(path), offset // 160 + 1, body),
            )

    rows = db.execute(
        "SELECT rowid, body FROM passages ORDER BY source, part"
    ).fetchall()
    counts = [terms(body) for _, body in rows]
    vocab = sorted(set().union(*counts))
    if not vocab:
        raise ValueError("no searchable words")
    matrix = np.array([[c[word] for word in vocab] for c in counts], dtype=float)
    idf = 1 + np.log((1 + len(rows)) / (1 + (matrix > 0).sum(axis=0)))
    weighted = np.array([unit(row * idf) for row in matrix])
    _, _, basis = np.linalg.svd(weighted, full_matrices=False)
    projection = (basis[:64] * idf).astype("<f4")
    db.execute("DELETE FROM model")
    db.execute(
        "INSERT INTO model VALUES(?,?)", (json.dumps(vocab), projection.tobytes())
    )
    for (rowid, _), row in zip(rows, matrix):
        vector = unit(projection @ row).astype("<f4")
        db.execute(
            "UPDATE passages SET embedding=? WHERE rowid=?", (vector.tobytes(), rowid)
        )
    print(f"Indexed {len(rows)} passages, {len(vocab)} terms")


def query(db, question, limit):
    model = db.execute("SELECT vocab, projection FROM model").fetchone()
    if model is None:
        raise ValueError("ingest documents first")
    vocab_json, blob = model
    vocab = json.loads(vocab_json)
    projection = np.frombuffer(blob, "<f4").reshape(-1, len(vocab))
    counts = terms(question)
    needle = unit(projection @ [counts[word] for word in vocab])
    hits = []
    for source, part, body, vector in db.execute("SELECT * FROM passages"):
        score = float(needle @ np.frombuffer(vector, "<f4"))
        if score > 1e-6:
            hits.append((score, source, part, body))
    if not hits:
        print("No matching passages.")
    for score, source, part, body in sorted(hits, key=lambda hit: (-hit[0], *hit[1:3]))[
        :limit
    ]:
        print(f"[{score:.3f}] {source}#{part}\n{body}\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("rag.sqlite3"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("ingest").add_argument("files", nargs="+", type=Path)
    search = commands.add_parser("query")
    search.add_argument("question")
    search.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()
    if args.command == "query" and (not args.db.is_file() or args.limit < 1):
        parser.error("ingest documents first and use a positive limit")
    try:
        with sqlite3.connect(args.db) as db:
            if args.command == "ingest":
                ingest(db, args.files)
            else:
                query(db, args.question, args.limit)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
