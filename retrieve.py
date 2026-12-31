"""Finds the world facts that matter for this turn (the 'R' in RAG).

Three sources, merged without duplicates:
  1. NAME MATCH   - if the action mentions a character/place/item (or its alias),
                    all facts about it are included.
  2. SEARCH       - the k facts most similar in meaning to the action + recent story.
  3. ALWAYS RULES - core world rules are included on every turn.
"""
import re
import time


def retrieve(col, world, action, recent_passages, k=6):
    start = time.time()
    by_name, by_search, always = {}, {}, {}

    low = action.lower()
    for e in world["entries"]:
        if e["type"] == "rule":
            continue
        names = [e["name"]] + e.get("aliases", [])
        if any(re.search(rf"\b{re.escape(n.lower())}\b", low) for n in names if len(n) > 2):
            for fact in e["facts"]:
                by_name[fact] = {"fact": fact, "source": f"name match: {e['name']}", "distance": None}

    if col.count() > 0 and k > 0:
        query = " ".join([action] + list(recent_passages[-2:]))
        res = col.query(query_texts=[query], n_results=min(k, col.count()))
        for meta, dist in zip(res["metadatas"][0], res["distances"][0]):
            by_search[meta["fact"]] = {"fact": meta["fact"], "source": "search",
                                       "distance": round(float(dist), 3)}

    for meta in col.get(where={"always": True})["metadatas"]:
        always[meta["fact"]] = {"fact": meta["fact"], "source": "always rule", "distance": None}

    merged = {}
    for group in (by_name, by_search, always):
        for fact, info in group.items():
            merged.setdefault(fact, info)
    return list(merged.values()), round(time.time() - start, 3)
