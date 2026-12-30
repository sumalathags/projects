import os
import re
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),  # Get free key from console.groq.com
    base_url="https://api.groq.com/openai/v1"
)

deployment_name = "llama-3.3-70b-versatile"


def generate_course(skill, level, num_modules=5):
    # Same code as above — works identically
    print("Sending a test completion job")
    response = client.chat.completions.create(
        model=deployment_name,
        messages=[
            {"role": "system", "content": "You are an AI course generator."},
            {
                "role": "user",
                "content": f"Generate a course outline for {skill} at {level} level with exactly {num_modules} modules. List each module with a title and a brief description containing refrence link to learn.",
            },
        ],
        max_tokens=1000,
    )
    generated_response = response.choices[0].message.content

    # Match numbered modules like "1. **Title**" or "Module 1: Title"
    module_pattern = r"(?:\d+\.\s*\*\*(.+?)\*\*|(?:\*\*|#{1,3}\s*)?Module\s\d+:\s*(.+))"
    matches = re.findall(module_pattern, generated_response)
    module_titles = [m[0] or m[1] for m in matches]

    # Split content by the same pattern to get descriptions
    split_pattern = r"(?:\d+\.\s*\*\*.+?\*\*|(?:\*\*|#{1,3}\s*)?Module\s\d+:.+)"
    module_descriptions = re.split(split_pattern, generated_response)[1:]
    clean_descriptions = [desc.strip() for desc in module_descriptions]

    if len(module_titles) != len(clean_descriptions):
        print("⚠ Warning: Titles and Descriptions count mismatch!")

    course_modules = [{"title": title, "description": desc} for title, desc in zip(module_titles, clean_descriptions)]
    return course_modules

# Call the function
if __name__ == "__main__":
    skill = input("Enter skill to learn: ")
    level = input("Enter level (beginner/intermediate/advanced): ")
    
    modules = generate_course(skill, level)
    
    for i, module in enumerate(modules, 1):
        print(f"\n📘 Module {i}: {module['title']}")
        print(f"   {module['description']}")