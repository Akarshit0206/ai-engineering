import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq


ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("API key not found")

client = Groq(api_key=api_key)
model = "openai/gpt-oss-120b"

prompt= "Harry Potter Movie-Serie vs Books"
message= {
    "role":"user",
    "content": prompt
}
messages= [message]

#Without streaming
# res= client.chat.completions.create(model= model, messages= messages)
# ans= res.choices[0].message.content
# print(ans)

stream= client.chat.completions.create(model= model, messages= messages, stream=True)

for chunk in stream:
    content= chunk.choices[0].delta.content
    if content:
        print(content, end="", flush=True)