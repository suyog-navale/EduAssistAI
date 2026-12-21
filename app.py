import uuid
import pandas as pd
import streamlit as st
import db
from engine import LESSONS, SUBJECTS, Tutor, summarize, make_quiz, grade, recommend

st.set_page_config(page_title="EduAssist AI", page_icon="📚", layout="wide")
db.init()

st.markdown("""
<style>
.block-container {max-width:1200px;padding-top:2rem;padding-bottom:3rem;}
[data-testid="stSidebar"] {background:#103e34;}
[data-testid="stSidebar"] * {color:#f1f9f4;}
[data-testid="stSidebar"] [data-baseweb="radio"] {padding:.25rem;}
[data-testid="stSidebar"] button {color:#17352e;}
[data-testid="stMetric"] {background:white;border:1px solid #dbe7e1;border-radius:16px;padding:18px;}
.hero {background:linear-gradient(115deg,#104b3e,#23785e);color:white;padding:28px 32px;border-radius:20px;margin:0 0 20px;}
.hero h1 {font-size:2.5rem;line-height:1.15;margin:8px 0;color:white;font-weight:750;}
.hero p {color:#e2f2e9;margin:0;font-size:1.06rem;max-width:620px;}
.kicker {font-size:.75rem;letter-spacing:.12em;font-weight:700;color:#d6eebd;}
.card {background:white;border-radius:16px;border:1px solid #dbe7e1;padding:18px 20px;min-height:140px;}
.card h3 {margin:3px 0 8px;font-size:1.15rem;color:#143c31;}
.card p {margin:0;color:#526962;font-size:.94rem;}
[data-testid="stChatMessage"] {background:white;border-radius:15px;padding:14px;}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_tutor():
    return Tutor()

PAGES = ["Overview", "AI Tutor", "Notes Studio", "Practice Quiz", "My Progress", "Lesson Library"]
if "nav" not in st.session_state: st.session_state.nav = "Overview"
def go(page): st.session_state.nav = page
with st.sidebar:
    st.markdown("## 📚 EduAssist AI")
    st.caption("YOUR PERSONAL LEARNING SPACE")
    page = st.radio("Navigate", PAGES, key="nav", label_visibility="collapsed")
    st.divider()
    st.markdown("**SDG 4 · Quality Education**")
    st.caption("Learn at your own pace. No paid API required.")
    st.markdown("**Local study profile**")
    st.caption("Progress stays in a SQLite file on this computer. Intended for one learner.")
    with st.expander("Privacy & reset"):
        st.caption("Questions and notes are not saved to the database. Reset clears local quiz scores and activity.")
        if st.button("Clear all progress"):
            db.reset()
            for key in ("chat", "quiz", "quiz_result", "notes_result"):
                st.session_state.pop(key, None)
            st.rerun()

attempts = db.attempts()
activity = db.counts()
total = sum(a["total"] for a in attempts)
correct = sum(a["score"] for a in attempts)
accuracy = round(100 * correct / total) if total else 0

if page == "Overview":
    st.markdown('<div class="hero"><div class="kicker">SDG 4 · QUALITY EDUCATION</div><h1>Learn smarter, at your own pace.</h1><p>Build your AI and Python skills with a local tutor, focused study notes and adaptive practice.</p></div>', unsafe_allow_html=True)
    a,b,c,d = st.columns(4)
    a.metric("Lessons available", len(LESSONS))
    b.metric("Tutor answers", activity.get("tutor", 0))
    c.metric("Quizzes completed", len(attempts))
    d.metric("Quiz accuracy", f"{accuracy}%" if total else "—")
    st.subheader("Continue learning")
    c1,c2,c3 = st.columns(3)
    for col, icon, title, desc, target in [
        (c1,"💬","Ask the AI Tutor","Get clear, grounded explanations and practical examples.","AI Tutor"),
        (c2,"📝","Summarize notes","Turn lengthy study material into essential points.","Notes Studio"),
        (c3,"🎯","Practice a quiz","Test your knowledge and get immediate feedback.","Practice Quiz")]:
        with col:
            st.markdown(f'<div class="card"><span style="font-size:24px">{icon}</span><h3>{title}</h3><p>{desc}</p></div>',unsafe_allow_html=True)
            st.button(f"Open {target}", use_container_width=True, on_click=go,args=(target,))
    st.divider()
    left,right = st.columns([1.2,1])
    with left:
        st.subheader("Your recommended next step")
        subject = recommend(attempts)[0]
        st.info(f"**{subject}** — " + ("Review your lowest-scoring subject first." if attempts and any(x["subject"]==subject for x in attempts) else "Start with a foundation topic and check your understanding."))
        st.button("Explore lessons", on_click=go,args=("Lesson Library",))
    with right:
        st.subheader("What you can study")
        for s in SUBJECTS:
            st.write(f"**{s}** · {sum(x['subject']==s for x in LESSONS)} lessons")

elif page == "AI Tutor":
    st.title("AI Tutor")
    st.caption("Ask about AI, Machine Learning, Python, Deep Learning, NLP or Generative AI.")
    subject = st.selectbox("Limit to a subject",["All subjects", *SUBJECTS])
    if "chat" not in st.session_state: st.session_state.chat=[]
    left,right = st.columns([4,1])
    with left: st.info("Try: What is supervised learning? · Explain Python loops · What is tokenization?")
    with right:
        if st.button("Clear chat"): st.session_state.chat=[]; st.rerun()
    def show_response(msg):
        st.markdown(msg["text"])
        if msg.get("lesson"):
            st.markdown("**Example:** " + msg["lesson"]["example"])
            st.markdown("**Try this next:** " + msg["lesson"]["tip"])
            st.caption(f"Source: EduAssist lesson library · {msg['lesson']['title']} · TF-IDF similarity {msg['score']:.2f} (not a probability)")
    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            show_response(msg) if msg["role"]=="assistant" else st.write(msg["text"])
    query=st.chat_input("Type a study question",max_chars=500)
    if query and query.strip():
        lesson,score=get_tutor().answer(query,subject)
        st.session_state.chat.append(dict(role="user",text=query))
        with st.chat_message("user"): st.write(query)
        msg=dict(role="assistant",text=lesson["definition"] if lesson else "I couldn't find a reliable match in my lesson library. Try a more specific question on a supported subject.", lesson=lesson,score=score)
        st.session_state.chat.append(msg)
        with st.chat_message("assistant"): show_response(msg)
        if lesson: db.log("tutor",lesson["subject"])
    st.caption("Retrieval-based tutor: explanations come from 24 curated lessons; it does not browse or generate unrestricted answers.")

elif page == "Notes Studio":
    st.title("Notes Studio")
    st.caption("Extract the main sentences from your own study material using NLP.")
    sample = "Machine learning is a branch of AI that learns patterns from data. Supervised learning uses labeled training examples. Unsupervised learning finds patterns without target labels. Model evaluation measures performance on unseen data. Overfitting occurs when a model memorizes training data and generalizes poorly. Good data quality helps a model learn reliable patterns."
    notes=st.text_area("Paste your study notes",value=sample,height=210,max_chars=20000)
    count=st.slider("Maximum summary sentences",1,8,3)
    if st.button("Summarize notes",type="primary"):
        if not notes.strip(): st.warning("Please enter some notes first.")
        else:
            st.session_state.notes_result=(summarize(notes,count),len(notes.split()))
            db.log("summary","Notes")
    if "notes_result" in st.session_state:
        points, original=st.session_state.notes_result
        result="\n".join(f"- {p}" for p in points)
        st.subheader("Key takeaways")
        st.markdown(result)
        a,b=st.columns(2)
        a.metric("Original words",original)
        b.metric("Summary words",sum(len(p.split()) for p in points))
        st.download_button("Download summary", result,"study-summary.md","text/markdown")
        st.caption("Extractive summary: selected sentences are preserved from your text. Check important details before using it.")

elif page == "Practice Quiz":
    st.title("Practice Quiz")
    st.caption("Build a fresh quiz from the lesson bank and receive feedback on each answer.")
    s1,s2=st.columns([2,1])
    subject=s1.selectbox("Subject",SUBJECTS+["All subjects"])
    count=s2.selectbox("Number of questions",[3,4,5])
    if st.button("Generate quiz",type="primary"):
        st.session_state.quiz=make_quiz(subject,count)
        st.session_state.quiz_subject=subject
        st.session_state.quiz_key=uuid.uuid4().hex
        st.session_state.pop("quiz_result",None)
    if "quiz" in st.session_state:
        quiz=st.session_state.quiz
        key=st.session_state.quiz_key
        st.subheader(f"{st.session_state.quiz_subject} · {len(quiz)} questions")
        with st.form("quiz_form"):
            answers={}
            for i,q in enumerate(quiz,1):
                st.markdown(f"**{i}. Which concept matches this description?** {q['prompt']}")
                answers[q["id"]]=st.radio("Choose an answer",q["options"],index=None,key=f"{key}_{q['id']}",label_visibility="collapsed")
                st.divider()
            submitted=st.form_submit_button("Submit quiz",type="primary")
        if submitted and "quiz_result" not in st.session_state:
            if any(v is None for v in answers.values()): st.warning("Answer every question before submitting.")
            else:
                score=grade(quiz,answers)
                st.session_state.quiz_result=(score,answers.copy())
                db.save_attempt(key,st.session_state.quiz_subject,score,len(quiz))
        if "quiz_result" in st.session_state:
            score, saved=st.session_state.quiz_result
            st.success(f"Score: {score}/{len(quiz)} ({score/len(quiz):.0%}) — your result is saved.")
            for q in quiz:
                ok=saved[q["id"]]==q["answer"]
                st.markdown(f"{'✅' if ok else '❌'} **{q['answer']}** — {q['explanation']}" + ("" if ok else f" (Your answer: {saved[q['id']]})"))
            st.caption("Generate a new quiz to record another attempt.")

elif page == "My Progress":
    st.title("My Progress")
    st.caption("Track your practice and identify topics to revise.")
    a,b,c=st.columns(3)
    a.metric("Quizzes completed",len(attempts)); b.metric("Questions answered",total); c.metric("Quiz accuracy",f"{accuracy}%" if total else "—")
    if attempts:
        frame=pd.DataFrame(attempts)
        chart=frame.groupby("subject")[["score","total"]].sum()
        chart["Accuracy (%)"]=(100*chart.score/chart.total).round(1)
        st.subheader("Accuracy by subject")
        for name, row in chart.iterrows():
            st.write(f"**{name}** · {row['Accuracy (%)']}% ({int(row['score'])}/{int(row['total'])})")
            st.progress(float(row["Accuracy (%)"])/100)
        st.subheader("Recent attempts")
        display=frame[["subject","score","total","created"]].rename(columns={"subject":"Subject","score":"Correct","total":"Questions","created":"Date (UTC)"})
        st.dataframe(display,hide_index=True,use_container_width=True)
        st.download_button("Export my results",display.to_csv(index=False),"eduassist-progress.csv","text/csv")
    else: st.info("Complete a quiz to see your scores and subject-level progress here.")
    st.subheader("Recommended study path")
    for i,s in enumerate(recommend(attempts),1):
        st.write(f"{i}. **{s}**")
    st.caption("Priority is calculated using aggregate quiz accuracy for individual subjects, followed by unattempted subjects; it is not a prediction of ability.")

elif page=="Lesson Library":
    st.title("Lesson Library")
    st.caption("Explore the curated knowledge base that powers your tutor and quizzes.")
    subject=st.selectbox("Subject filter",["All subjects", *SUBJECTS])
    term=st.text_input("Search lessons",placeholder="e.g. neural networks")
    filtered=[x for x in LESSONS if (subject=="All subjects" or x["subject"]==subject) and term.lower() in (x["title"]+" "+x["aliases"]+" "+x["definition"]).lower()]
    st.write(f"{len(filtered)} lessons")
    for x in filtered:
        with st.expander(f"{x['title']} · {x['subject']}"):
            st.write(x["definition"])
            st.write("**Example:** "+x["example"])
            st.write("**Practice:** "+x["tip"])
    if not filtered: st.info("No matching lessons. Try a different keyword.")
