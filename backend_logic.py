import google.generativeai as genai
import pandas as pd
import json
import os
import time
from dotenv import load_dotenv

class CurriculumBackend:
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
        self.db_path = "user_projects.json"
        if not os.path.exists(self.db_path):
            with open(self.db_path, "w") as f: json.dump({}, f)

    def generate_curriculum(self, skill, level, semesters, industry):
        if not self.api_key:
            return pd.DataFrame()
        prompt = f"Generate a JSON list for a {level} curriculum in {skill} for {industry} ({semesters} semesters). Use keys: 'Semester', 'Module Name', 'Key Outcomes'."
        try:
            model = genai.GenerativeModel('gemini-1.5-flash')
            response = model.generate_content(prompt)
            raw_text = response.text.strip()
            if "```json" in raw_text:
                raw_text = raw_text.split("```json")[1].split("```")[0].strip()
            return pd.DataFrame(json.loads(raw_text))
        except Exception as e:
            return pd.DataFrame()

    def save_project(self, email, project_data):
        try:
            with open(self.db_path, "r") as f: db = json.load(f)
            if email not in db: db[email] = []
            db[email].append({"skill": project_data['skill'], "content": project_data['df'].to_dict(orient='records')})
            with open(self.db_path, "w") as f: json.dump(db, f, indent=4)
        except: pass

    def get_user_history(self, email):
        with open(self.db_path, "r") as f: db = json.load(f)
        return db.get(email, [])