import json
import streamlit as st

# -------------------------------
# Initialize session state safely
# -------------------------------
if "index" not in st.session_state:
    st.session_state.index = 0
    st.session_state.score = 0
    st.session_state.show_feedback = False
    st.session_state.last_correct = None

# -------------------------------
# Load 10 Grade 7 questions
# -------------------------------
with open("questions.json", "r", encoding="utf-8") as f:
    active_questions = json.load(f)

# -------------------------------
# Quiz Loop
# -------------------------------
if st.session_state.index < len(active_questions):
    q = active_questions[st.session_state.index]
    st.subheader(f"Question {st.session_state.index+1} of {len(active_questions)}")

    # Show question text
    st.write(q["question"])

    # Show options
    choice = st.radio("Choose an answer:", q["options"], key=f"radio_{st.session_state.index}")

    # Submit button
    if st.button("Submit", key=f"submit_{st.session_state.index}"):
        if choice == q["answer"]:
            st.session_state.last_correct = True
            st.session_state.score += 1
        else:
            st.session_state.last_correct = False
        st.session_state.show_feedback = True

    # Feedback
    if st.session_state.show_feedback:
        if st.session_state.last_correct:
            st.success("✅ Correct!")
        else:
            st.error(f"❌ Incorrect. {q.get('explanation','')}")

    # Navigation
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("Previous", key=f"prev_{st.session_state.index}") and st.session_state.index > 0:
            st.session_state.index -= 1
            st.session_state.show_feedback = False
            st.rerun()
    with col2:
        if st.button("Next", key=f"next_{st.session_state.index}"):
            st.session_state.index += 1
            st.session_state.show_feedback = False
            st.rerun()
    with col3:
        if st.button("Back to Top", key="top_btn"):
            st.session_state.index = 0
            st.session_state.show_feedback = False
            st.rerun()
    with col4:
        if st.button("Reset Quiz", key="reset_btn"):
            st.session_state.index = 0
            st.session_state.score = 0
            st.session_state.show_feedback = False
            st.rerun()
else:
    # End of quiz
    st.subheader("🎉 Summary")
    st.write(f"Score: {st.session_state.score}/{len(active_questions)}")
    percent = (st.session_state.score / len(active_questions)) * 100
    st.write(f"Percentage: {percent:.1f}%")

    if percent >= 80:
        st.success("🌟 Gold Achievement")
    elif percent >= 60:
        st.info("🥈 Silver Achievement")
    elif percent >= 40:
        st.warning("🥉 Bronze Achievement")
    else:
        st.error("💡 Keep practicing!")

    if st.button("Reset Quiz", key="reset_btn_summary"):
        st.session_state.index = 0
        st.session_state.score = 0
        st.session_state.show_feedback = False
        st.rerun()
