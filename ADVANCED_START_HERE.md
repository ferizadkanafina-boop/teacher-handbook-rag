# Module 4 — start here

## What is included

This is the full project with the original vector retriever preserved and an additional cross-encoder/source-selection retriever. Data and LLM prompts are unchanged. No API keys are packaged.

1. Extract this ZIP to a NEW folder, for example `Documents\Teacher_Handbook_Advanced`. Do not run inside the ZIP. Keep your old Module 3 folder as a backup.
2. Double-click `start_windows.bat`. Keep its black window open. This creates a virtual environment and opens Streamlit, normally at http://127.0.0.1:8501. If the old app is still running, close its terminal first.
3. Click **Build / rebuild document index**. First use downloads the embedding model.
4. Click **Ask the handbook**. Choose **baseline**, enter a single-topic question and click **Search documents**. Repeat using **improved**. First improved search downloads the reranker; this can take several minutes.
5. For generated answers, enter your existing Google API key privately in the app. Use the same working URL, Bearer authentication and model as Module 3. Full URL: `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`. No new account or paid API is required by the local evaluation scripts. Your provider's available quota still applies to answer generation.
6. Double-click **evaluate_windows.bat** to rerun the actual experiment on your computer. No API key required. Wait for `Done` and read the final percentage. First evaluation downloads models if they are not cached. The evaluation database is separate from the app database.
7. Open **Evaluation results** in the app after the script finishes; refresh the browser if needed. Read `ADVANCED_RESULTS.md` and inspect `evidence/advanced_results.json`. Packaged measurements were made during preparation, not on your laptop. Use your own rerun when recording the video, and use the actual numbers it produces.
8. Follow `DEMO_MODULE4.md` for a new 2–3 minute recording. Show the app and report; keep the API key hidden. A Module 3 video does not demonstrate this improvement.
9. Upload the changed/new source files and folders to your existing GitHub repository, retaining folder paths. Commit the changes. Do not upload `.venv`, `.runtime`, downloaded models, or a real `.env` file. For web upload drag selected project files and the `tests`, `data`, `evidence` folders; do not flatten folders. The old README remains useful, but read `ADVANCED_REPORT.md` for Module 4.
10. Put the new video link in `ADVANCED_REPORT.md` and `Module_4_Advanced_RAG_Ferizad_Kanafina.txt`. Replace `PENDING_NEW_MODULE_4_VIDEO_URL`; check sharing in a private browser window. Upload only the completed TXT to the course and click Submit. The platform allows one upload attempt.

## Files to show the reviewer

- `ADVANCED_KICKOFF.md`: pre-measurement objective, controls and hypothesis.
- `advanced_cases.json`: fixed questions and source labels.
- `advanced_retrieval.py`: actual enhancement.
- `evaluate_advanced.py`: automatic comparison.
- `ADVANCED_RESULTS.md` and `evidence/advanced_results.json`: measurements and raw evidence.
- `ADVANCED_REPORT.md`: decisions, limitations, conclusions and video.

## Interpretation

The target is context precision, not final answer accuracy. Improved retrieval uses fewer chunks and adds a reranker. Both contribute to the measured result. Check correct-source coverage as a guardrail. The strategy supports single-topic questions; it can omit evidence for questions requiring several policies.
