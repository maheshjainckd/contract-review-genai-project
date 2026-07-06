"""All prompt templates in one place, easy to find and tune."""

SYSTEM_PROMPT = (
    "You are an AI assistant that helps back-office teams review legal contracts. "
    "You read contract text, extract key clauses, obligations and dates, and flag "
    "risky terms in simple language. You always respond with valid JSON only, "
    "with no extra text before or after it."
)

ANALYSIS_PROMPT = """Analyze the contract text below and respond ONLY with valid JSON in exactly this format:

{{
  "summary": "3-4 sentence plain-English summary of the contract",
  "contract_type": "e.g. Service Agreement, NDA, Employment Contract",
  "parties": ["names of the parties involved"],
  "key_dates": [
    {{"date": "the date or deadline", "event": "what happens on this date"}}
  ],
  "key_clauses": [
    {{"clause_type": "e.g. Termination, Payment, Liability",
      "clause_text": "short quote or close paraphrase from the contract",
      "explanation": "why this clause matters, in simple words"}}
  ],
  "obligations": ["main obligations each party must fulfil"],
  "risks": [
    {{"risk_level": "High or Medium or Low",
      "clause": "the clause or wording causing the risk",
      "issue": "what the risk is",
      "recommendation": "what the reviewer should do about it"}}
  ]
}}

Rules:
- risk_level must be exactly "High", "Medium" or "Low".
- If something is not present in the contract, return an empty list for that field.
- Do not invent information that is not in the contract text.

CONTRACT TEXT:
{contract_text}
"""