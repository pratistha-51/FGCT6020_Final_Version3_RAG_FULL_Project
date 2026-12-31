"""Run this first: checks Python, packages, Ollama (the AI) and ChromaDB (the memory)."""
import sys
from importlib import metadata

from config import MODEL, WORLD_FILE

problems = 0

print("0) Checking Python and packages")
print("   Python", sys.version.split()[0])
if sys.version_info[:2] not in [(3, 11), (3, 12)]:
    print("   WARNING: use Python 3.11 (or 3.12). Newer versions often fail to install ChromaDB.")
    problems += 1
for pkg in ["streamlit", "ollama", "chromadb", "onnxruntime", "numpy", "tokenizers", "pytest"]:
    try:
        print(f"   {pkg:12s} {metadata.version(pkg)}")
    except metadata.PackageNotFoundError:
        print(f"   {pkg:12s} MISSING -> run: python -m pip install -r requirements.txt")
        problems += 1
try:
    from tokenizers import Tokenizer
    if not hasattr(Tokenizer, "enable_truncation"):
        print('   PROBLEM: tokenizers is too new. Run: python -m pip install "tokenizers>=0.21,<0.22"')
        problems += 1
except ImportError:
    pass

from llm_utils import generate

print(f"1) Testing the AI model {MODEL} ... (first run can take a minute)")
try:
    text, secs = generate([{"role": "user", "content": "Say hello in five words."}], 0.5, 20)
    print("   SUCCESS:", text, f"({secs} s)")
except Exception as e:
    print("   FAILED:", e)
    print("   Fix: open the Ollama app, then run: ollama pull", MODEL)
    problems += 1

print("2) Testing the memory (ChromaDB + embeddings) ... (first run downloads ~80 MB)")
try:
    from lore import load_world, build_index
    from retrieve import retrieve
    world = load_world(WORLD_FILE)
    col = build_index(world)
    facts, secs = retrieve(col, world, "I ask Mira to guide us to Calder.", [])
    print(f"   SUCCESS: {col.count()} facts stored, {len(facts)} retrieved in {secs} s")
    for f in facts:
        print("    -", f["fact"], f"[{f['source']}]")
except Exception as e:
    print("   FAILED:", e)
    problems += 1

print()
print("ALL CHECKS PASSED. Start the app with run_app.bat" if problems == 0
      else f"{problems} problem(s) found. Fix them using the messages above.")
