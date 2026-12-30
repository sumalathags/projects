import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),  # Get a free key from console.groq.com
    base_url="https://api.groq.com/openai/v1",
)

deployment_name = "llama-3.3-70b-versatile"


def generate_question(skill_name, module_name):
    prompt = f"Generate a follow-up question that should be asked after a learner completes the {module_name} module of the {skill_name} skill."
    response = client.chat.completions.create(
        model=deployment_name,
        messages=[
            {"role": "system", "content": "You are a follow-up agent."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=300,
    )
    return response.choices[0].message.content


def generate_feedback(question, answer):
    prompt = f"Provide feedback on the learner's answer: {answer} to the follow-up question: {question}."
    response = client.chat.completions.create(
        model=deployment_name,
        messages=[
            {"role": "system", "content": "You are a follow-up agent."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=1000,
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    skill = input("Enter skill name: ")
    module = input("Enter module name: ")
    question = generate_question(skill, module)
    print(f"\nGenerated follow-up question:\n{question}\n")

    answer = input("Enter learner answer for feedback: ")
    feedback = generate_feedback(question, answer)
    print(f"\nGenerated feedback:\n{feedback}\n")
