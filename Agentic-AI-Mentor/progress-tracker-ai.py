import os
from openai import OpenAI
import streamlit as st

total_modules = 5
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),  # Get a free key from console.groq.com
    base_url="https://api.groq.com/openai/v1",
)
# You need to set `GROQ_API_KEY` in your environment
deployment_name = "llama-3.3-70b-versatile"

@st.dialog("Track Progress")
def track_progress(learning_history, module_finished):
    completed_count = len(module_finished)
    progress = completed_count / total_modules
    prompt = (
        f"You are a learning progress tracking agent. Analyze the learner's learning history: {learning_history} "
        "and summarize their progress in four concise lines."
    )

    if not learning_history:
        return "📌 You have not completed any module yet. Start learning to track progress!"

    with st.spinner("Generating Progress"):
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": "You are a progress tracking agent."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=300,
        )

    if response:
        st.progress(progress)
        st.write(f"{len(module_finished)} module(s) completed")
        st.write(response.choices[0].message.content)
    else:
        st.write("No response from the model.")
 