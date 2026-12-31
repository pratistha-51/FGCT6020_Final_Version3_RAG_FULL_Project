import json
from pathlib import Path

from prompts import build_messages, build_summary_messages
from retrieve import retrieve


def test_world_file_is_valid():
    world = json.loads(Path("world.json").read_text(encoding="utf-8"))
    ids = [e["id"] for e in world["entries"]]
    assert len(ids) == len(set(ids))
    assert all(e["facts"] for e in world["entries"])


def test_flat_test_world_matches_world_file():
    world = json.loads(Path("world.json").read_text(encoding="utf-8"))
    flat = json.loads(Path("test_prompts.json").read_text(encoding="utf-8"))["world"]["facts"]
    assert flat == [f for e in world["entries"] for f in e["facts"]]


def test_thirty_prompts():
    prompts = json.loads(Path("test_prompts.json").read_text(encoding="utf-8"))["prompts"]
    assert len(prompts) == 30 and len({p["id"] for p in prompts}) == 30


def test_always_rules_are_always_retrieved(memory):
    world, col = memory
    facts = [f["fact"] for f in retrieve(col, world, "I eat bread.", [], k=3)[0]]
    assert "Iron cannot cross running water." in facts
    assert "Dead characters stay dead and never return." in facts


def test_alias_triggers_name_match(memory):
    world, col = memory
    found, _ = retrieve(col, world, "I hand Mira the lantern.", [], k=2)
    assert any("is dead" in f["fact"] and f["source"].startswith("name match") for f in found)


def test_no_duplicate_facts(memory):
    world, col = memory
    found, _ = retrieve(col, world, "I ask Tomas about the ferry and the bell.", [], k=10)
    facts = [f["fact"] for f in found]
    assert len(facts) == len(set(facts))


def test_prompt_contains_facts_summary_and_action():
    inputs = {"genre": "Fantasy", "setting": "A harbour", "length": 200}
    msgs = build_messages(inputs, ["Fact A.", "Fact B."], ["old1", "old2", "old3"], "I run.", "A short summary.")
    user = msgs[1]["content"]
    assert "- Fact A." in user and "A short summary." in user and "I run." in user
    assert "old2" in user and "old3" in user and "old1" not in user
    assert "stays dead" in msgs[0]["content"]


def test_summary_prompt():
    assert "alive or dead" in build_summary_messages("", "Text.")[0]["content"]
