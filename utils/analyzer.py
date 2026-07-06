import os
import json

from dotenv import load_dotenv
from groq import Groq

from utils.prompts import SYSTEM_PROMPT, ANALYSIS_PROMPT

load_dotenv()  # loads GROQ_API_KEY from the .env file

# If Groq ever retires this model, pick a current one from
# https://console.groq.com/docs/models and change only this line.
MODEL_NAME = "openai/gpt-oss-120b"

# Simple guard so very long contracts don't exceed free-tier token limits.
MAX_CHARS = 30000


def clean_json(raw_text):
    """Model should return pure JSON, but this makes parsing robust:
    keep everything between the first '{' and the last '}'."""
    start = raw_text.find("{")
    end = raw_text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object found in the model response.")
    return raw_text[start:end + 1]


def analyze_contract(contract_text):
    """Send contract text to the LLM, return the analysis as a Python dict."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY missing. Add it to your .env file.")

    client = Groq(api_key=api_key)

    if len(contract_text) > MAX_CHARS:
        contract_text = contract_text[:MAX_CHARS]

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",
             "content": ANALYSIS_PROMPT.format(contract_text=contract_text)},
        ],
        temperature=0.2,  # low temperature = consistent, factual output
        response_format={"type": "json_object"},  # ask API for valid JSON
    )

    raw = response.choices[0].message.content
    return json.loads(clean_json(raw))