from openai import OpenAI
import os
import re
import json

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

deployment_name = "llama-3.3-70b-versatile"


def normalize_content(content):
    content = content.strip()
    # Remove markdown code fences
    content = re.sub(r"^```json\s*|\s*```$", "", content.strip(), flags=re.I)
    return content


def parse_quiz_content(content):
    content = normalize_content(content)
    try:
        data = json.loads(content)
        if isinstance(data, list):
            cleaned = []
            for item in data:
                if not isinstance(item, dict):
                    continue
                question = item.get("question") or item.get("prompt")
                options = item.get("options")
                answer = item.get("answer")
                if question and isinstance(options, dict) and answer:
                    cleaned.append(
                        {
                            "question": str(question).strip(),
                            "options": {k: str(v).strip() for k, v in options.items() if k in ["A", "B", "C", "D"]},
                            "answer": str(answer).strip().upper(),
                        }
                    )
            if cleaned:
                return cleaned
    except json.JSONDecodeError:
        pass

    pattern = re.compile(
        r"(?ms)^\s*(?:\d+)[\).]?\s*(.+?)\s*\n\s*A[\).]?\s*(.+?)\s*\n\s*B[\).]?\s*(.+?)\s*\n\s*C[\).]?\s*(.+?)\s*\n\s*D[\).]?\s*(.+?)\s*\n.*?(?:Answer|Correct Answer|Correct answer)[:\s]*([A-D])",
        re.IGNORECASE,
    )
    questions = []
    for match in pattern.finditer(content):
        questions.append(
            {
                "question": match.group(1).strip(),
                "options": {
                    "A": match.group(2).strip(),
                    "B": match.group(3).strip(),
                    "C": match.group(4).strip(),
                    "D": match.group(5).strip(),
                },
                "answer": match.group(6).strip().upper(),
            }
        )
    if questions:
        return questions

    # Fallback: parse by manual block extraction
    blocks = re.split(r"(?m)^\s*\d+[\).]?\s+", content)
    if len(blocks) > 1:
        fallback = []
        for block in blocks[1:]:
            lines = [line.strip() for line in block.splitlines() if line.strip()]
            if len(lines) < 6:
                continue
            q_text = lines[0]
            options = {}
            answer = None
            for line in lines[1:]:
                option_match = re.match(r"^([A-D])[\).]?\s*(.+)$", line, re.I)
                if option_match:
                    options[option_match.group(1).upper()] = option_match.group(2).strip()
                    continue
                answer_match = re.match(r"^(?:Answer|Correct Answer|Correct answer)[:\s]*(\w)$", line, re.I)
                if answer_match:
                    answer = answer_match.group(1).upper()
            if len(options) == 4 and answer in options:
                fallback.append({"question": q_text, "options": options, "answer": answer})
        if fallback:
            return fallback

    return []


def generate_quiz(skill_name, module_title, module_description=""):
    prompt = (
        f"Generate a quiz with 5 multiple-choice questions for the '{module_title}' module "
        f"of the {skill_name} skill. Use the module description to inform the questions: {module_description}. "
        "Return the output as valid JSON only. The JSON array should contain objects with keys: question, options, and answer. "
        "Each options value should be an object with A, B, C, and D keys. The answer must be one of A, B, C, or D."
    )
    response = client.chat.completions.create(
        model=deployment_name,
        messages=[
            {"role": "system", "content": "You are a quiz generator agent."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=1000,
    )
    content = response.choices[0].message.content
    quiz = parse_quiz_content(content)
    if quiz:
        return quiz
    return [{
        "question": "Unable to parse quiz. Please try again.",
        "options": {"A": "N/A", "B": "N/A", "C": "N/A", "D": "N/A"},
        "answer": "A",
    }]


def evaluate_quiz(quiz, answers):
    quiz_text = []
    for idx, question in enumerate(quiz, 1):
        options_text = "\n".join([f"{key}. {value}" for key, value in question["options"].items()])
        quiz_text.append(f"{idx}. {question['question']}\n{options_text}\nCorrect Answer: {question['answer']}")
    quiz_body = "\n\n".join(quiz_text)

    answer_lines = "\n".join([f"{idx}. {answers.get(idx, 'No answer')}" for idx in range(1, len(quiz) + 1)])
    prompt = (
        "You are a quiz evaluation agent. Review the learner's answers for the quiz below, "
        "score each answer, and provide feedback for each question. Also provide an overall score out of 5."
        f"\n\nQuiz:\n{quiz_body}\n\nLearner Answers:\n{answer_lines}"
    )
    response = client.chat.completions.create(
        model=deployment_name,
        messages=[
            {"role": "system", "content": "You are a quiz evaluation agent."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=1000,
    )
    return response.choices[0].message.content
