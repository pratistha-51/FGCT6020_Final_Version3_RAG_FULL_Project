import re
import sys
import zlib
from pathlib import Path

import pytest
from chromadb.api.types import EmbeddingFunction

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class FakeEmbedder(EmbeddingFunction):
    """Tiny offline embedder so tests need no model download."""
    def __init__(self):
        pass

    def __call__(self, input):
        out = []
        for text in input:
            v = [0.0] * 64
            for w in re.findall(r"\w+", text.lower()):
                v[zlib.crc32(w.encode()) % 64] += 1.0
            out.append(v)
        return out

    @staticmethod
    def name():
        return "fake-embedder"


@pytest.fixture
def memory(tmp_path):
    from lore import load_world, build_index
    world = load_world("world.json")
    return world, build_index(world, db_path=str(tmp_path / "db"), embedder=FakeEmbedder())
