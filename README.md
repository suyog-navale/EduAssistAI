# EduAssist AI

**SDG 4 – Quality Education | Lenovo Bharat Cares Capstone Project**

EduAssist AI is an offline, single-learner educational assistant designed to support learning in Artificial Intelligence, Machine Learning, Python, Deep Learning, Natural Language Processing (NLP), and Generative AI.

The application provides an interactive learning experience through an AI Tutor, Notes Studio, Practice Quiz, Progress Tracking, and a searchable Lesson Library. It runs locally without requiring API keys, paid subscriptions, or a GPU.

## Key Features

- **AI Tutor:** Retrieves relevant educational explanations using TF-IDF vectorization and cosine similarity.
- **Notes Studio:** Summarizes user-provided notes by identifying and ranking important sentences.
- **Practice Quiz:** Generates randomized concept-based quizzes with explanations and scoring.
- **My Progress:** Tracks quiz performance, identifies weaker subjects, and recommends areas for revision.
- **Lesson Library:** Provides searchable educational lessons, examples, and revision tips.
- **Offline Operation:** Uses local processing and SQLite storage without external AI API dependencies.

## Technology Stack

- **Programming Language:** Python
- **Frontend:** Streamlit
- **NLP:** TF-IDF, Cosine Similarity, Scikit-learn
- **Database:** SQLite
- **Data Storage:** JSON
- **Testing:** Python Unittest and Streamlit AppTest

## How It Works

EduAssist AI uses local NLP techniques and predefined educational content to provide relevant learning assistance.

1. The learner interacts with the application through its Streamlit interface.
2. The AI Tutor processes queries using a TF-IDF word and bigram vectorizer trained on 24 curated lessons.
3. Cosine similarity identifies relevant educational content using a matching threshold of 0.13.
4. Notes Studio extracts important sentences using similarity-based ranking.
5. Practice Quiz generates questions and distractors from the educational lesson library.
6. Quiz scores and activity information are stored locally using SQLite.
7. The Progress Dashboard uses recorded quiz performance to recommend subjects for revision.

**Technical Note:** The AI Tutor uses retrieval-based NLP rather than a generative Large Language Model (LLM). Similarity scores do not represent statistical confidence, and retrieved explanations may not always be correct.

## Application Screenshots

Screenshots of the actual working application are available in the project's `screenshots` folder.

They demonstrate the application interface and its major functionalities, including:

- Overview Dashboard
- AI Tutor
- Notes Studio
- Practice Quiz
- My Progress
- Lesson Library

[View Application Screenshots](screenshots/)

## Project Structure

```text
EduAssistAI/
│
├── app.py
├── engine.py
├── db.py
├── requirements.txt
├── README.md
├── test-results.txt
│
├── data/
│   └── lessons.json
│
├── .streamlit/
│   └── config.toml
│
├── tests/
│
└── screenshots/
```

## Installation and Setup

### Prerequisites

- Python 3.11 or 3.12
- Visual Studio Code (recommended)
- Git

### Steps to Run

**1. Clone the repository**

```powershell
git clone https://github.com/suyog-navale/EduAssistAI.git
cd EduAssistAI
```

**2. Create a virtual environment**

```powershell
py -3.12 -m venv .venv
```

If Python 3.11 is installed, use `py -3.11` instead.

**3. Activate the virtual environment**

```powershell
.\.venv\Scripts\Activate.ps1
```

**4. Install dependencies**

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**5. Run the application**

```powershell
python -m streamlit run app.py
```

**6. Open the application**

Navigate to:

`http://localhost:8501`

To stop the application, press `Ctrl + C` in the terminal.

If PowerShell blocks virtual environment activation, use the virtual environment's Python executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Internet access is required for the initial dependency installation. The application itself processes learning activities locally.

## Testing

Run the automated test suite using:

```powershell
python -m unittest discover -s tests -v
```

The tests cover:

- Query matching and subject filtering.
- Unknown and blank query handling.
- Notes summarization.
- Quiz generation and scoring.
- Adaptive subject recommendations.
- Persistent SQLite storage.
- Simulated Streamlit end-to-end application flow.

These tests verify application functionality but do not measure real-world educational outcomes or guarantee model accuracy.

## Data Storage and Privacy

EduAssist AI uses a local SQLite database to store learning activity and quiz scores.

- Raw learner notes and queries are not written to SQLite.
- Quiz scores and activity information are stored locally.
- The database is created automatically when the application runs for the first time.
- The application is designed for local, single-learner use.

The application should not be exposed as a public multi-user service without implementing appropriate authentication and data isolation.

## Limitations and Future Enhancements

### Current Limitations

- Limited educational knowledge base containing curated lessons.
- English-only educational content.
- TF-IDF-based retrieval may occasionally return irrelevant explanations.
- No user authentication or cloud-based synchronization.
- The similarity threshold has not been calibrated against a real-world evaluation dataset.

### Future Enhancements

- Expand the educational knowledge base with verified learning resources.
- Introduce multilingual learning support.
- Integrate semantic embeddings for improved content retrieval.
- Implement individual learner profiles and personalized progress tracking.
- Improve accessibility and conduct educational usability testing.

## Project Objective and SDG Alignment

EduAssist AI supports **United Nations Sustainable Development Goal 4 (Quality Education)** by providing accessible, technology-assisted learning resources and opportunities for self-paced learning.

The project explores how lightweight AI and NLP techniques can be used to create an accessible educational support system without requiring expensive computing resources or paid AI services.

**SDG 4 Reference:** https://sdgs.un.org/goals/goal4

---

**Developed as part of the Lenovo Bharat Cares Capstone Project.**