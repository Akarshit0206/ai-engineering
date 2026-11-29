import time
from pathlib import Path
from src.resume_screening.clients.groq import client
from src.resume_screening.configs.models import openAI_model
from src.resume_screening.messages.system_message import system_message
from src.resume_screening.messages.user_message import user_message
from src.resume_screening.utils.read_resume import read_resume
from src.resume_screening.utils.json_parser import parse_json
from src.resume_screening.services.resume_parser import parse_resume
from src.resume_screening.services.score_generator import final_score
from src.resume_screening.schemas.job_desc_schema import JobDesc

messages= [system_message, user_message]
response_format={
    "type" : "json_object"
}

res= client.chat.completions.create(
    model=openAI_model,
    messages=messages,
    response_format=response_format,
    temperature=0.0,
    max_completion_tokens=4096,
)
raw_json= res.choices[0].message.content
job_desc_json= parse_json(raw_json);
job= JobDesc(**job_desc_json)

resume_folder = Path("resumes")
all_results=[]
for file_path in resume_folder.iterdir():
    #C:\Users\Pratyush\padho_with_pratyush\week1\day5\resumes\abhay resume new - Abhay Singh.pdf
    if file_path.suffix.lower() not in [".pdf", ".docx"]:
        continue
    print("\nProcessing:", file_path.name)
    resume_text = read_resume(file_path)
    parsed_resume=parse_resume(resume_text) # llm call1
    time.sleep(5)

    result = final_score(job, parsed_resume) #llm caLL2
    time.sleep(5)

    print("Score:", result.score)
    all_results.append({
        "name": parsed_resume.name,
        "score": result.score,
        "details": result.details
    })
all_results.sort(
    key=lambda candidate: candidate["score"],
    reverse=True
)
top_2 = all_results[:2]
worst_2 = all_results[-2:]


print("TOP 2 CANDIDATES")
for candidate in top_2:

    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"
    )

    print(candidate["details"])

print("LOWEST 2 CANDIDATES")
for candidate in worst_2:

    print(
        candidate["name"],
        "-",
        candidate["score"],
        "%"
    )
    print(candidate["details"])


