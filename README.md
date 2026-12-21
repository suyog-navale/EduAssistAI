# EduAssist AI
**SDG 4 — Quality Education | Lenovo Bharat Cares capstone prototype**

An offline, single-learner study assistant for foundational AI, ML, Python, Deep Learning, NLP and Generative AI. No API keys, subscriptions or GPU required.

## Run in Windows VS Code
1. Install Python 3.11 or 3.12 and Git (for publishing). Extract the ZIP.
2. In VS Code choose File > Open Folder and select the EduAssistAI directory (the folder containing app.py).
3. Open Terminal > New Terminal (PowerShell).
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
If Python 3.11 is installed instead, use `py -3.11`. If PowerShell blocks activation, avoid changing policy:
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Open http://localhost:8501. Stop with Ctrl+C. Internet is needed for the initial Python dependency installation only. Use VS Code's Python: Select Interpreter to choose .venv. If the port is busy, add `--server.port 8502`.

## How it works
- Overview: live lesson, answer, quiz and accuracy metrics.
- AI Tutor: TF-IDF word/bigram vectorizer fitted on 24 curated lessons, cosine similarity retrieval and threshold 0.13; subject filter and unmatched-query fallback. Similarity is not statistical confidence. It is not a generative LLM and can retrieve an incorrect lesson.
- Notes Studio: ranks source sentences by similarity to their TF-IDF centroid, returns the best sentences in original order. It does not invent text or guarantee complete coverage.
- Practice Quiz: randomly assembles definition-to-concept questions and within-subject distractors from the library. No external AI generation. Answers and explanations appear after submission. Score is stored once per attempt.
- My Progress: uses aggregate accuracy to recommend weak individual subjects, then unattempted subjects. Export scores as CSV.
- Lesson Library: searchable lessons, examples and revision tips.

Data flow: learner input -> Streamlit -> local NLP / quiz functions -> explanation / score -> SQLite for activity and scores -> progress dashboard. Raw notes or queries are not written to SQLite. The single local database is shared by app sessions on the same server; do not expose publicly without authentication and isolation.

## Files
- app.py — Streamlit interface
- engine.py — NLP, quiz generation, scoring and recommendations
- db.py — SQLite access (creates data/progress.sqlite3 on first run)
- data/lessons.json — original educational lesson content
- .streamlit/config.toml — green theme, disables usage statistics
- tests/ — automated core and Streamlit AppTest checks
- test-results.txt — recorded automated test output
- screenshots/ — live screenshots when capture is available

## Test
```powershell
python -m unittest discover -s tests -v
```
The tests cover query matching, unknown/blank queries, subject filter, summarization, quiz assembly/scoring, adaptive ranking, persistent storage and a simulated Streamlit end-to-end flow. They do not measure educational outcomes or real-world model accuracy. Example: ask "What is supervised learning?", summarize sample notes, generate a three-question quiz, submit all answers, open My Progress.

## Publish to GitHub (mandatory before submission)
Sign in at https://github.com/new and create a public repository named EduAssistAI. Do not initialize it with another README. Review source and avoid uploading your local progress database, secret files, or virtual environment (ignored by .gitignore).
```powershell
git init
git add .
git commit -m "Initial EduAssist AI capstone"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/EduAssistAI.git
git push -u origin main
```
Replace YOUR_USERNAME with your GitHub username. If Git asks for identity, use git config user.name and git config user.email with your preferred values. Authenticate using Git Credential Manager/browser; do not put tokens in source code. Alternatively upload the extracted project files via GitHub's Add file > Upload files, including .streamlit and tests. Open the repository URL in an incognito browser to verify it is accessible. Paste the actual URL in report section 7 and export the final Word document to PDF.

## Screenshot checklist
Run the app and use Windows Win+Shift+S to capture each completed screen: Overview, AI Tutor after a real question, Notes Studio after summarization, Practice Quiz after submission, My Progress with the result, Lesson Library with a lesson expanded. Use screenshots from your actual app (not mockups); insert images in report section 6. The quiz score can be a demonstration result and should be labeled accordingly.

## Limitations and improvement
The knowledge base is small and English-only. The heuristic match threshold is not calibrated; an unmatched query may still receive an imperfect match. No user accounts, no cloud hosting and no clinical/educational outcome claims. Future enhancements can include multilingual lessons, vetted expanded datasets, user-specific storage, semantic embeddings, richer adaptive practice and accessibility testing.

SDG reference: United Nations Sustainable Development Goal 4 — https://sdgs.un.org/goals/goal4
