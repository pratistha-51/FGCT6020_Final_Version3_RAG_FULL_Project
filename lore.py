"""Loads the author's story world and stores it in a ChromaDB memory.

Each fact becomes one entry in the vector database. Aliases (e.g. "Mira" for
"Captain Mira Voss") are added to the stored text so searches find them.
"""
import json
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions

COLLECTION = "world_facts"


def load_world(path="world.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def default_embedder():
    # all-MiniLM-L6-v2 sentence embeddings (runs locally, downloads ~80 MB once)
    return embedding_functions.DefaultEmbeddingFunction()


def build_index(world, db_path="chroma_db", embedder=None):
    """Create a fresh memory from the world file (rebuilt on every start, so it is never out of date)."""
    client = chromadb.PersistentClient(path=db_path)
    try:
        client.delete_collection(COLLECTION)
    except Exception:
        pass
    col = client.create_collection(COLLECTION, embedding_function=embedder or default_embedder())
    ids, docs, metas = [], [], []
    for e in world["entries"]:
        aliases = ", ".join(e.get("aliases", []))
        for i, fact in enumerate(e["facts"]):
            ids.append(f"{e['id']}_{i}")
            docs.append(f"{fact} (also known as: {aliases})" if aliases else fact)
            metas.append({"entry": e["id"], "type": e["type"], "name": e["name"],
                          "always": bool(e.get("always", False)), "fact": fact})
    try:
        col.add(ids=ids, documents=docs, metadatas=metas)
    except AttributeError as e:
        if "enable_truncation" in str(e):
            raise RuntimeError('tokenizers is too new. Run: python -m pip install "tokenizers>=0.21,<0.22"') from e
        raise
    return col


def add_fact(col, fact, number):
    """Add one extra fact typed by the author while the app is running."""
    col.upsert(ids=[f"extra_{number}"], documents=[fact],
               metadatas=[{"entry": "extra", "type": "extra", "name": "extra",
                           "always": False, "fact": fact}])
