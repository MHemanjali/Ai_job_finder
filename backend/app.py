from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import re
import os
import docx2txt
import fitz

app = Flask(__name__)
CORS(app)

ADZUNA_APP_ID = "789cc022"  # Replace with your real Adzuna App ID
ADZUNA_APP_KEY = "7b9396ee54445567712509c3d9258f3f"  # Replace with your real Adzuna App Key
ADZUNA_COUNTRY = "us"  # Default to US

UPLOAD_FOLDER = "../uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def extract_skills_from_resume(file_path):
    text = ""
    if file_path.endswith(".docx"):
        text = docx2txt.process(file_path)
    elif file_path.endswith(".pdf"):
        pdf = fitz.open(file_path)
        for page in pdf:
            text += page.get_text()
    elif file_path.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    else:
        return []

    skills_db = [
        "python", "java", "c++", "c#", "sql", "excel", "machine learning",
        "deep learning", "nlp", "tableau", "power bi", "aws", "azure",
        "google cloud", "react", "angular", "vue.js", "node.js", "express",
        "django", "flask", "git", "html", "css", "javascript",
        "pandas", "numpy", "scikit-learn", "tensorflow", "keras",
        "docker", "kubernetes", "ci/cd", "linux", "bash scripting",
        "spark", "hadoop", "etl", "airflow", "data visualization",
        "rest api", "soap api", "graphql", "microservices",
        "blockchain", "solidity", "web3", "ethical hacking",
        "network security", "penetration testing", "system administration",
        "robotics", "embedded systems", "arduino", "raspberry pi",
        "seo", "sem", "content marketing", "google analytics",
        "figma", "adobe xd", "wireframing", "usability testing",
        "agile", "scrum", "project management", "product management",
        "tensorflow", "pytorch", "opencv", "spacy", "transformers",
        "rest", "soap", "api testing", "postman"
    ]

    found = [skill for skill in skills_db if re.search(rf"\b{skill}\b", text.lower())]
    return list(set(found))

def get_jobs_from_adzuna(skills):
    if not skills:
        return []

    query = " ".join(skills[:3])  # Top 3 skills for reliable matches

    for country in ["in", "us"]:
        url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
        params = {
            "app_id": ADZUNA_APP_ID,
            "app_key": ADZUNA_APP_KEY,
            "results_per_page": 30,
            "what": query
        }
        response = requests.get(url, params=params)
        print(f"DEBUG QUERY: {query}, COUNTRY: {country}, STATUS: {response.status_code}")

        if response.status_code == 200:
            jobs = response.json().get("results", [])
            if jobs:
                job_list = []
                for job in jobs:
                    job_list.append({
                        "title": job.get("title"),
                        "company": job.get("company", {}).get("display_name", "Unknown"),
                        "location": job.get("location", {}).get("display_name", "Unknown"),
                        "url": job.get("redirect_url")
                    })
                return job_list

    return []

@app.route("/")
def home():
    return "Job Recommendation API is running 🚀"

@app.route("/upload_resume", methods=["POST"])
def upload_resume():
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400

    file = request.files["resume"]
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    skills = extract_skills_from_resume(file_path)
    jobs = get_jobs_from_adzuna(skills)

    return jsonify({"skills": skills, "jobs": jobs})

if __name__ == "__main__":
    app.run(debug=True)
