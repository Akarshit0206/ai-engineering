import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from time import sleep

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("API key not found")

client = Groq(api_key=api_key)
model = "openai/gpt-oss-120b"

JD="""
We are hiring a Backend Python Developer.

Requirements:
- Strong Python
- FastAPI or Django
- PostgreSQL
- Docker
- AWS
- REST APIs
- 2+ years of experience
"""
RESUME="""
Name: Rahul Sharma

Experience:
3 years as a Software Developer.

Skills:
Python, FastAPI, MySQL, Docker,
REST APIs, Git

Projects:
Built a food delivery backend using
FastAPI and MySQL.

Deployed applications using Docker.
"""

def ask_llm(system_prompt:str, user_prompt:str)->str:
    msg_sys= {
        "role":"system",
        "content":system_prompt
    }
    msg_usr={
        "role":"user",
        "content":user_prompt
    }
    messages= [msg_sys, msg_usr]

    res= client.chat.completions.create(model= model, messages=messages)
    ans= res.choices[0].message.content
    return ans

#Step-1: Extact skills from JobDesc
def extract_skills_from_JobD():
    system_prompt="""
 You are an expert resume parser and skill extraction assistant.

    Your task is to extract skills
    explicitly mentioned in the provided Job Description.

    1. Do not add any false information only use the informtaion from provided data
    2. Only return the skills & no other information
    """

    user_prompt=f"""
    Extract the skills from the provided Job Description
    {JD}
    """
    return ask_llm(system_prompt, user_prompt)
    

#Step-2: extract skills from Resume
def extract_skills_from_resume():
    system_prompt="""
 You are an expert resume parser and skill extraction assistant.

    Your task is to extract skills
    explicitly mentioned in the provided resume.

    1. Do not add any false information only use the informtaion from provided data
    2. Only return the skills & no other information
    """

    user_prompt=f"""
    Extract the skills from the provided Job Description
    {RESUME}
    """
    return ask_llm(system_prompt, user_prompt)
    

#Step-3: match skills
def match_skills(jd, candidate):
    system_prompt="""
    You are a professional HR assistant. compare the skills of candidate and the skills required in the JD and produce a final score between
    1 and 100. also produce a short verdict whther the candidate is a good fit for the role.

    FORMAT:
    1. Matching Skills: Matching/Total
    2. Final Score:
    
    Verdict: One word answer GoodFit/Not a Good fit
    Reason: Single line explaination where the candidate failed
    """
    user_prompt=f"""
    Compare and matc h the skills
    JD:
    {jd}
    Candidate:
    {candidate}
    """
    return ask_llm(system_prompt, user_prompt)


req_skills= extract_skills_from_JobD();
sleep(2);

candidate_skills= extract_skills_from_resume();
sleep(2);

score= match_skills(req_skills, candidate_skills)
print(score)