import os
import json
import streamlit as st
from dotenv import load_dotenv
from advanced_retrieval import AdvancedStore
from rag import (EmbeddingClient, Store, LLMClient, answer_question,
                 ROOT, MODEL, load_chunks)

load_dotenv(ROOT / ".env")
st.set_page_config(page_title="Teacher Handbook RAG", page_icon="📚", layout="wide")
st.title("📚 Teacher Handbook Assistant")
st.caption("Find answers in a fictional school handbook, with visible source passages.")
st.info("Demo dataset: Riverside Demo School. These are invented policies, not official IB or school guidance.")

@st.cache_resource
def resources():
    return AdvancedStore(EmbeddingClient())

with st.sidebar:
    st.header("Connect your LLM")
    url = st.text_input("Full chat/completions API URL", value=os.getenv("LLM_URL", ""),
                        placeholder="https://HOST/openai/deployments/DEPLOYMENT/chat/completions")
    key = st.text_input("API key", value=os.getenv("LLM_API_KEY", ""), type="password")
    default_auth = 1 if os.getenv("LLM_AUTH") == "bearer" else 0
    auth = st.selectbox("Authentication", ["dial", "bearer"], index=default_auth)
    model = st.text_input("Model name (only if your provider requires it)",
                         value=os.getenv("LLM_MODEL", ""))
    st.caption("Enter keys only here on your computer. They are not written to the project files.")
    if st.button("Test LLM connection"):
        try:
            with st.spinner("Contacting LLM..."):
                result = LLMClient(url, key, auth, model).complete([
                    {"role": "user", "content": "Reply with: Connection successful"}])
            st.success(result)
        except Exception as exc:
            st.error(str(exc))
    st.divider()
    st.write("Local embeddings: " + MODEL)
    st.write("384 dimensions · cosine similarity")
    st.write("Database: Qdrant local, stored on this computer")
    if st.button("Build / rebuild document index", type="primary"):
        try:
            with st.spinner("Downloading embedding model if needed, then indexing..."):
                count = resources().ingest()
            st.success(f"Stored {count} document chunks with real dense vectors.")
            st.session_state["index_ready"] = True
        except Exception as exc:
            st.error("Index setup failed: " + str(exc))
            st.caption("First use needs internet to download the embedding model. See README troubleshooting.")

ask, dataset, evaluation = st.tabs(["Ask the handbook", "Dataset & pipeline", "Evaluation results"])
with ask:
    mode = st.radio("Retrieval mode", ["improved", "baseline"], horizontal=True)
    st.caption("Improved: rerank 12 candidates and return one complete source. Best suited to single-topic questions. First use downloads a local reranker.")
    st.write("Try: What must I include in a 40-minute lesson plan?")
    st.write("Try: How should I report a safeguarding concern?")
    question = st.text_input("Your question", max_chars=1000)
    c1, c2 = st.columns(2)
    search = c1.button("1. Search documents")
    generate = c2.button("2. Search and generate answer", type="primary")
    if search or generate:
        try:
            with st.spinner("Embedding question and searching local vectors..."):
                store = resources()
                passages = store.search(question, mode=mode)
            st.session_state["passages"] = passages
            st.session_state["searched_question"] = question
            st.session_state.pop("answer", None)
            if generate:
                with st.spinner("Generating an answer from retrieved passages..."):
                    st.session_state["answer"] = answer_question(
                        question, passages, LLMClient(url, key, auth, model))
        except Exception as exc:
            st.error(str(exc))
    if "answer" in st.session_state:
        st.subheader("Answer")
        st.write(st.session_state["answer"])
    if "passages" in st.session_state:
        st.subheader("Retrieved evidence")
        st.caption("Results for: " + st.session_state["searched_question"] +
                   ". Scores show similarity, not factual confidence.")
        for p in st.session_state["passages"]:
            with st.expander(f"[{p['id']}] {p['title']} — cosine {p['score']:.3f}", expanded=True):
                st.write(p["text"])
                st.caption(f"Source: {p['file']} · chunk {p['chunk']} · {p['provenance']}")
with dataset:
    st.subheader("How it works")
    st.write("Documents → 120-word chunks (25-word overlap) → local 384-dimensional embeddings → persistent Qdrant.")
    st.write("Baseline: question → embedding → top four cosine matches → LLM. Improved: top 12 matches → local cross-encoder → one complete source → LLM.")
    chunks = load_chunks()
    st.metric("Source documents", len({p["id"] for p in chunks}))
    st.metric("Prepared chunks", len(chunks))
    st.dataframe([{k:p[k] for k in ("id", "title", "topic", "file", "provenance")}
                   for p in {p["id"]:p for p in chunks}.values()], hide_index=True)
    st.caption("No student data is included. Retrieved excerpts are sent to the configured LLM provider.")

with evaluation:
    st.subheader("Module 4: measured retrieval improvement")
    st.caption("Retrieval-only, authored single-topic benchmark. This does not measure final answer accuracy.")
    report = ROOT / "ADVANCED_RESULTS.md"
    if report.exists():
        st.markdown(report.read_text(encoding="utf-8"))
    else:
        st.info("Run evaluate_windows.bat to generate the comparison report.")
    st.caption("Packaged results were measured during preparation. Rerun evaluation on your computer to replace them with your own results.")
