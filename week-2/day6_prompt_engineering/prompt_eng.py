import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

ROOT_DIR= Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

api_key= os.getenv("GROQ_API_KEY")
if(not api_key):
    raise ValueError("Api key not found")

client= Groq(api_key= api_key)
model= "openai/gpt-oss-20b"

def llm_res(prompt):
    message={
        "role": "user",
        "content": prompt
    }
    messages=[message]

    res= client.chat.completions.create(model=model, messages=messages)
    ans= res.choices[0].message.content
    return ans

bad_prompt= """
This is a user complaint:
My laptop is not working
claissy this issue
"""

ideal_prompt= """
#ROLE:
You are an expert, empathetic AI customer support assistant for TechNova, a mobile and laptop hardware company.

#TASK:
Classify incoming customer complaints into one of the following categories: [Hardware Issue, Software Issue, Billing/Warranty, General Inquiry].

#CONSTRAINTS:
-classify the issue in the given categories

#FALLBACK:
If the user's input is nonsensical, in an unsupported language, completely unrelated to mobile/laptop support, or lacks enough detail to classify, set the category Other.

#OUTPUT FORMAT:
Your answer should be in one word only. The one word shoud be one of the categories given in constraints


#USER_INPUT:
\"\"\"
my laptop is not working
\"\"\"
"""

print(llm_res(bad_prompt))
print()
print("="*50)
print()
print(llm_res(ideal_prompt))