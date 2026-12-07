import json
import os
import streamlit as st
from groq import Groq

st.set_page_config(page_title="AI Quiz Generator", page_icon="📝", layout="centered")
st.title("AI Quiz Generator")

api_key = os.getenv("GROQ_API_KEY") or st.text_input("Groq API Key", type="password")

topic = st.text_input("Quiz Topic", placeholder="e.g., World History, Python Basics")
num_questions = st.slider("Number of Questions", min_value=1, max_value=10, value=5)
difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])

if "quiz" not in st.session_state:
    st.session_state.quiz = None
if "submitted" not in st.session_state:
    st.session_state.submitted = False

if st.button("Generate Quiz", type="primary"):
    if not api_key:
        st.error("Please enter your Groq API key or set GROQ_API_KEY.")
    elif not topic.strip():
        st.error("Please enter a quiz topic.")
    else:
        client = Groq(api_key=api_key)
        prompt = (
            f"Create a {difficulty} multiple-choice quiz on '{topic}' with {num_questions} questions. "
            "Return ONLY valid JSON with this structure:\n"
            '{"questions": [{"question": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], "answer": "A) ...", "explanation": "..."}]}'
        )
        with st.spinner("Generating quiz..."):
            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",  # Free-tier Groq model; swap to "openai/gpt-oss-120b" if preferred
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0.4,
            )
            data = json.loads(response.choices[0].message.content)
            st.session_state.quiz = data.get("questions", [])
            st.session_state.submitted = False

if st.session_state.quiz:
    user_answers = {}
    for idx, q in enumerate(st.session_state.quiz):
        st.subheader(f"Q{idx + 1}. {q['question']}")
        user_answers[idx] = st.radio(
            "Choose an answer:",
            q["options"],
            key=f"q_{idx}",
            index=None,
        )

    if st.button("Submit Quiz"):
        st.session_state.submitted = True

    if st.session_state.submitted:
        score = 0
        st.divider()
        for idx, q in enumerate(st.session_state.quiz):
            chosen = user_answers.get(idx)
            correct = q["answer"]
            is_correct = chosen == correct
            if is_correct:
                score += 1
                st.success(f"Q{idx + 1}: Correct ({correct})")
            else:
                st.error(f"Q{idx + 1}: Your answer: {chosen or 'None'} | Correct: {correct}")
            st.caption(q.get("explanation", ""))
        st.info(f"Final Score: {score} / {len(st.session_state.quiz)}")