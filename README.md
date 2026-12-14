# Module 4: Advanced RAG

Start with [ADVANCED_START_HERE.md](ADVANCED_START_HERE.md). The design and measured comparison are in [ADVANCED_REPORT.md](ADVANCED_REPORT.md). Run `evaluate_windows.bat` to reproduce the benchmark.

# Teacher Handbook RAG Assistant

A Python application that answers questions using twelve annotated,
fictional school handbook documents and displays supporting sources.

## Technology

- Streamlit interface
- FastEmbed: BAAI/bge-small-en-v1.5, 384-dimensional embeddings
- Persistent local Qdrant database with cosine vector search
- Gemini 3.5 Flash-Lite for answer generation

## Run locally

Requires Python 3.12.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Alternatively, run `start_windows.bat` on Windows.

## Configure Gemini

In the app sidebar, enter:

- API URL: `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`
- API key: your own Gemini API key
- Authentication: `bearer`
- Model: `gemini-3.5-flash-lite`

Click **Test LLM connection**, then **Build / rebuild document index**.
The first index build downloads the embedding model.

Enter a question and click **Search and generate answer**.

## Tests

```bash
python -m pytest -q tests
python evaluate.py
```

Stop the app before running database evaluation.

## Limitations

The handbook is fictional. Answers may contain errors and should be
checked against the displayed sources. Never upload API keys or real
student information.

See PROJECT.md for the design, dataset, evaluation, and demonstration video.
