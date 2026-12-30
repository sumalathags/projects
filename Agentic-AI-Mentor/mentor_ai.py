# pip install openai
# pip install streamlit

import os
import importlib.util
import streamlit as st


def load_module_from_path(name, filename):
    base = os.path.dirname(__file__)
    path = os.path.join(base, filename)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Load agents from their script files (handles hyphens in filenames)
course_mod = load_module_from_path("course_generator_ai", "course-generator-ai.py")
generate_course = course_mod.generate_course

question_mod = load_module_from_path("question_feedback_generator", "question-feedback-generator.py")
generate_question = question_mod.generate_question
generate_feedback = question_mod.generate_feedback

progress_mod = load_module_from_path("progress_tracker_ai", "progress-tracker-ai.py")
track_progress = progress_mod.track_progress

quiz_mod = load_module_from_path("quiz_generator_ai", "quiz-generator-ai.py")
generate_quiz = quiz_mod.generate_quiz
evaluate_quiz = quiz_mod.evaluate_quiz

# Store state
# Session state defaults
if "module_status" not in st.session_state:
    st.session_state.module_status = [False] * 5  # Tracks which modules are complete
if "current_module" not in st.session_state:
    st.session_state.current_module = 0
if "current_quiz" not in st.session_state:
    st.session_state.current_quiz = None
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "quiz_feedback" not in st.session_state:
    st.session_state.quiz_feedback = None
if "learning_history" not in st.session_state:
    st.session_state.learning_history = []
if "completed_modules" not in st.session_state:
    st.session_state.completed_modules = set()

# Sidebar (Left) - Skill & Level Input

with st.sidebar:
    st.title("AI-Powered Learning Mentor")
    st.title("Learning Input")
    skill = st.text_input("Enter the Main Skill:")
    level = st.selectbox("Select Your Level:", ["Beginner", "Intermediate", "Advanced"])
    generate_button = st.button("Generate Course")
    progress_track = st.button("Track my Progress")


# Button to generate course
tab1, tab2 = st.tabs(["Course Details", "Learning History"])

# Display Course Outline

with tab1:
    if generate_button:
        if skill and level:
            with st.spinner("Generating Course..."):
                course_outline = generate_course(skill, level)
                st.session_state.course_outline = course_outline
                st.success("Course Generated Successfully!")
        else:
            st.warning("Please enter skill and level!")
    if "course_outline" in st.session_state:
        st.markdown("### Course Modules:")
        for i, module in enumerate(st.session_state.course_outline):
            with st.expander(label=module["title"]):
                st.write(module["description"])
                if st.button(
                    f"✅ Mark Module {i+1} complete",
                    key=f"mark_{i}",
                    disabled=(i+1 in st.session_state.completed_modules),
                ):
                    with st.spinner("Generating module quiz..."):
                        st.session_state.current_quiz = generate_quiz(
                            skill,
                            module["title"],
                            module.get("description", ""),
                        )
                    st.session_state.current_question = None
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_feedback = None
                    st.session_state.current_module = i + 1
                    st.session_state.completed_modules.add(i + 1)
                    st.success(f"Module {i+1} marked as complete and quiz generated!")

        if st.session_state.current_quiz:
            st.subheader("Module Quiz")
            for q_index, question in enumerate(st.session_state.current_quiz, start=1):
                st.write(f"{q_index}. {question['question']}")
                choice = st.radio(
                    "Choose an option:",
                    options=list(question["options"].keys()),
                    format_func=lambda opt, opts=question["options"]: f"{opt}. {opts[opt]}",
                    key=f"quiz_{q_index}",
                )
                st.session_state.quiz_answers[q_index] = choice

            if st.button("Submit Quiz"):
                if len(st.session_state.quiz_answers) == len(st.session_state.current_quiz):
                    with st.spinner("Evaluating quiz answers..."):
                        feedback = evaluate_quiz(
                            st.session_state.current_quiz,
                            st.session_state.quiz_answers,
                        )
                    st.session_state.quiz_feedback = feedback
                    st.session_state.learning_history.append(
                        {
                            "module": st.session_state.course_outline[
                                max(0, st.session_state.current_module - 1)
                            ],
                            "quiz": st.session_state.current_quiz,
                            "answers": dict(st.session_state.quiz_answers),
                            "feedback": feedback,
                        }
                    )
                    st.success("Quiz submitted and evaluated.")
                else:
                    st.warning("Please answer all quiz questions before submitting.")

            if st.session_state.quiz_feedback:
                st.subheader("✅ Quiz Feedback")
                st.write(st.session_state.quiz_feedback)

                st.subheader("Quiz Results")
                for idx, question in enumerate(st.session_state.current_quiz, start=1):
                    selected = st.session_state.quiz_answers.get(idx)
                    correct = question["answer"]
                    st.write(f"**{idx}. {question['question']}**")
                    for option_key, option_text in question["options"].items():
                        if option_key == selected and option_key == correct:
                            st.success(f"{option_key}. {option_text} — Your answer (correct)")
                        elif option_key == selected and option_key != correct:
                            st.error(f"{option_key}. {option_text} — Your answer (incorrect)")
                        elif option_key == correct:
                            st.info(f"{option_key}. {option_text} — Correct answer")
                        else:
                            st.write(f"{option_key}. {option_text}")
                    st.write("---")

        elif "current_question" in st.session_state and st.session_state.current_question:
            st.subheader("Follow-up Question:")
            st.write(st.session_state.current_question)

            # Input for User Answer
            user_answer = st.text_area("Your Answer", key="user_answer")

            # Submit Answer Button
            if st.button("Submit Answer"):
                if user_answer.strip():
                    with st.spinner("Generating feedback..."):
                        feedback = generate_feedback(st.session_state.current_question, user_answer)

                    # Store in Learning History
                    st.session_state.learning_history.append(
                        {
                            "module": st.session_state.course_outline[
                                max(0, st.session_state.current_module - 1)
                            ],
                            "question": st.session_state.current_question,
                            "answer": user_answer,
                            "feedback": feedback,
                        }
                    )

                    # Display Feedback
                    st.subheader("✅ AI Feedback:")
                    st.write(feedback)

                    # Unlock next module
                    st.session_state.current_module += 1
                else:
                    st.warning("Please enter an answer before submitting.")

        # Final course completion button
        if st.button("Complete Course"):
            st.session_state.learning_history.append("Course Completed 🎉")
            st.success("You have successfully completed the course!")

    else:
        st.write("🎇Generate the course by filling skill and level")
with tab2:
    st.header("Learning History")
    if st.session_state.learning_history:
        for entry in st.session_state.learning_history:
            if isinstance(entry, dict):
                if entry.get("quiz"):
                    module_title = entry["module"].get("title", "Unknown module")
                    with st.expander(f"Quiz for {module_title}"):
                        st.write(f"**Module:** {module_title}")
                        for idx, question in enumerate(entry["quiz"], start=1):
                            st.write(f"{idx}. {question['question']}")
                            for option_key, option_text in question["options"].items():
                                selected = entry["answers"].get(idx)
                                marker = "✅" if option_key == selected else ""
                                st.write(f"- {option_key}. {option_text} {marker}")
                        st.write("---")
                        st.write("**Quiz Feedback:**")
                        st.write(entry.get("feedback"))
                elif entry.get("question"):
                    with st.expander(f"Q: {entry.get('question')}"):
                        st.write(f"Q: {entry.get('question')}")
                        st.write(f"Your A: {entry.get('answer')}")
                        st.write(f"AI Feedback: {entry.get('feedback')}")
                        st.write("---")
                else:
                    st.write(entry)
            else:
                st.write(entry)
    else:
        st.write("No progress yet.")

if progress_track:
    with st.spinner("Generating Progress..."):
        track_progress(st.session_state.learning_history, st.session_state.completed_modules)
 

#To run the application

#streamlit run mentor_ai.py     