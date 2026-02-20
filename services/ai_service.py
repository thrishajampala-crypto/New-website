from openai import OpenAI
from config import Config

client = OpenAI(api_key=Config.OPENAI_API_KEY)

def generate_lesson(topic, level):
    prompt = f"""
    Create a structured lesson for:
    Topic: {topic}
    Level: {level}

    Include:
    1. Introduction
    2. Explanation
    3. Example
    4. Short Quiz (5 questions)
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content