"""VERSION 3 (Final): AI storyteller with RAG memory. Run with:  streamlit run app.py"""
import streamlit as st

from config import MODEL, VERSION, TOP_K, WORLD_FILE
from llm_utils import generate
from logger import log_event, save_story
from lore import load_world, build_index, add_fact
from prompts import build_messages, build_summary_messages
from retrieve import retrieve

st.set_page_config(page_title="Storytelling Assistant V3", page_icon="📖")
st.title("📖 AI Storytelling Assistant")
st.caption(f"Version 3 (Final): LLM + RAG memory + rolling summary. Model: {MODEL}")


@st.cache_resource(show_spinner="Loading world memory (the first run downloads a small model)...")
def get_memory():
    world = load_world(WORLD_FILE)
    return world, build_index(world)


try:
    world, collection = get_memory()
except Exception as e:
    st.error(f"Could not start the memory system: {e}")
    st.stop()

for key, default in {"passages": [], "summary": "", "job": None, "has_draft": False,
                     "original": "", "secs": 0.0, "retrieved": [], "extra_facts": []}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ---- sidebar
GENRES = ["Fantasy", "Mystery", "Science fiction", "Adventure", "Horror"]
with st.sidebar:
    st.header("World")
    st.caption(f"{world['world']}: {collection.count()} facts in memory. Edit {WORLD_FILE} to change the world.")
    st.selectbox("Genre", GENRES, index=GENRES.index(world["genre"]) if world["genre"] in GENRES else 0, key="genre")
    st.text_input("Add a new fact (kept until the app restarts)", key="new_fact",
                  placeholder="Example: The ferry bell is made of brass.")

    def add_extra():
        fact = st.session_state.new_fact.strip()
        if fact:
            add_fact(collection, fact, len(st.session_state.extra_facts))
            st.session_state.extra_facts.append(fact)
            st.session_state.new_fact = ""

    st.button("Add fact", on_click=add_extra)
    for f in st.session_state.extra_facts:
        st.caption(f"+ {f}")
    st.header("Controls")
    st.selectbox("Tone", ["mysterious", "adventurous", "dark", "humorous", "hopeful"], key="tone")
    st.selectbox("Point of view", ["second person (you)", "first person (I)", "third person"], key="pov")
    st.slider("Words per passage", 100, 400, 200, 50, key="length")
    st.slider("Creativity (temperature)", 0.2, 1.2, 0.8, 0.1, key="temperature")
    st.header("Memory")
    st.slider("Facts to search (k)", 2, 10, TOP_K, key="top_k",
              help="Plus all name matches and always-rules. Too low misses facts; too high adds clutter.")
    st.checkbox("Use rolling summary (slower)", value=True, key="use_summary")


def current_inputs():
    s = st.session_state
    return {"genre": s.genre, "setting": world["setting"], "length": s.length, "tone": s.tone, "pov": s.pov}


# ---- callbacks
def request(job):
    st.session_state.job = job


def new_story():
    st.session_state.update(passages=[], summary="", has_draft=False, retrieved=[])


def accept():
    text = st.session_state.draft_box
    st.session_state.passages.append(text)
    st.session_state.has_draft = False
    log_event(VERSION, {"event": "accepted", "edited_by_user": text != st.session_state.original,
                        "final_text": text})
    if st.session_state.use_summary:
        st.session_state.job = "summarise"


def discard():
    st.session_state.has_draft = False
    log_event(VERSION, {"event": "discarded"})


# ---- main area
st.text_input("What happens? (your idea or action)", key="action",
              placeholder="Example: I ask Mira to guide us to Calder.")
c1, c2 = st.columns(2)
c1.button("Generate next passage", on_click=request, args=("generate",))
c2.button("Start new story", on_click=new_story)

job, st.session_state.job = st.session_state.job, None
if job == "generate":
    s = st.session_state
    if not s.action.strip():
        st.warning("Please type an idea or action first.")
    else:
        facts, rsecs = retrieve(collection, world, s.action, s.passages, k=s.top_k)
        messages = build_messages(current_inputs(), [f["fact"] for f in facts], s.passages, s.action, s.summary)
        try:
            with st.spinner("The AI is remembering and writing... this can take 10 to 60 seconds."):
                text, secs = generate(messages, s.temperature, s.length)
        except Exception as e:
            st.error(f"Could not reach the AI model. Is Ollama running? Details: {e}")
        else:
            s.draft_box, s.original, s.has_draft = text, text, True
            s.secs, s.retrieved = round(secs + rsecs, 2), facts
            log_event(VERSION, {"event": "generated", "turn": len(s.passages) + 1, "action": s.action,
                                "temperature": s.temperature, "k": s.top_k, "retrieved": facts,
                                "retrieval_seconds": rsecs, "messages": messages,
                                "output": text, "seconds": s.secs})
elif job == "summarise" and st.session_state.passages:
    try:
        with st.spinner("Updating the story memory..."):
            msgs = build_summary_messages(st.session_state.summary, st.session_state.passages[-1])
            summary, _ = generate(msgs, 0.2, 100)
        st.session_state.summary = summary
        log_event(VERSION, {"event": "summary_updated", "summary": summary})
    except Exception as e:
        st.warning(f"Could not update the summary: {e}")

for i, p in enumerate(st.session_state.passages, 1):
    st.markdown(f"**Part {i}**")
    st.write(p)
    st.divider()

if st.session_state.has_draft:
    st.subheader("New draft: review and edit")
    st.text_area("Draft", key="draft_box", height=260, label_visibility="collapsed")
    st.caption(f"Generated in {st.session_state.secs} seconds. You can edit the text before accepting.")
    with st.expander("What the AI remembered this turn"):
        for f in st.session_state.retrieved:
            st.markdown(f"- {f['fact']}  *({f['source']})*")
    d1, d2, d3 = st.columns(3)
    d1.button("Accept and add", on_click=accept, type="primary")
    d2.button("Regenerate", on_click=request, args=("generate",))
    d3.button("Discard", on_click=discard)

if st.session_state.summary:
    with st.expander("Story memory (rolling summary)"):
        st.write(st.session_state.summary)

if st.session_state.passages:
    st.download_button("Download story (.txt)", "\n\n".join(st.session_state.passages), file_name="story_v3.txt")
    if st.button("Save copy in outputs folder"):
        st.success(f"Saved: {save_story(VERSION, st.session_state.passages)}")
