import json
from src.resume_screening.schemas.match_result_schema import MatchResult
from ..clients.groq import client
from ..configs.models import openAI_model
from ..utils.json_parser import parse_json

def final_score(job, resume):
    match_schema = MatchResult.model_json_schema()
    # Exclude PII (name, email, phone) to enforce blind, unbiased evaluation
    blinded_resume = resume.model_dump_json(
        indent=2,
        exclude={"name", "email", "phone"}
    )

    system_prompt = f"""
    You are an objective, unbiased technical recruiter.
    Evaluate the candidate strictly on job-relevant qualifications: skills, experience, projects, and education requirements.

    ANTI-BIAS & FAIRNESS RULES:
    - Perform a blind evaluation: do NOT infer or consider age, gender, race, ethnicity, nationality, religion, socioeconomic background, or institution prestige.
    - Do NOT penalize non-traditional career paths, employment gaps, or different wording/terminology if the underlying skill or experience is equivalent.
    - Do NOT inflate scores for buzzwords or keyword stuffing without supporting experience or projects.
    - If a job requirement (such as minimum_experience) is null or not specified, treat that requirement as met and do NOT penalize the candidate for it.

    SCORING RUBRIC (Total: 0 to 100):
    - Required Skills (50 points): Proportional to the fraction of required_skills demonstrated in skills, experiences, or projects.
    - Preferred Skills (20 points): Proportional to the fraction of preferred_skills demonstrated.
    - Experience (20 points): Full 20 points if minimum_experience is met or null; partial credit if close; 0 if clearly unmet.
    - Education (10 points): Full 10 points if education_requirements are met or in progress as allowed; 0 otherwise.

    Return ONLY valid JSON matching this schema:
    {json.dumps(match_schema, indent=2)}

    Inside "details", include ONLY these keys:
    - "matching_skills": list of strings
    - "missing_important_skills": list of strings
    - "experience_requirement_met": boolean
    - "score_breakdown": object with "required_skills", "preferred_skills", "experience", "education" numeric scores
    - "final_verdict": concise, objective 1-2 sentence summary based strictly on the rubric
    """

    user_prompt = f"""
    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}

    BLINDED CANDIDATE RESUME:
    {blinded_resume}
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    response_format = {"type": "json_object"}
    response = client.chat.completions.create(
        model=openAI_model,
        messages=messages,
        response_format=response_format,
        temperature=0.0,
        max_completion_tokens=4096,
    )
    raw_json = response.choices[0].message.content
    data = parse_json(raw_json)
    return MatchResult(**data)