from dotenv import load_dotenv

load_dotenv()  # loads .env file into environment

# rag.py (STRUCTURED-FIRST VERSION)

import os
import json
from typing import Dict, Any
from typing import Optional


from pdf2image import convert_from_path
import pytesseract
from openai import OpenAI
import re

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# In-memory storage (simulate database)
structured_document: Optional[Dict[str, Any]] = None


# ---------------------------
# OCR
# ---------------------------
MORTGAGE_SCHEMA = {
    "borrower_name": "string",
    "borrower_ssn": "string",
    "property_address": "string",
    "loan_amount": "number",
    "loan_type": "string",
    "income": "number",
    "assets": "number",
    "liabilities": "number",
}


def extract_text_from_pdf(pdf_path: str) -> str:
    pages = convert_from_path(pdf_path)
    full_text = ""

    for page in pages:
        text = pytesseract.image_to_string(page)
        full_text += text + "\n"

    return full_text


# ---------------------------
# STRUCTURED EXTRACTION
# ---------------------------


def extract_structured_data(raw_text: str) -> Dict[str, Any]:
    """
    Use LLM to extract mortgage fields into strict JSON.
    """
    prompt = f"""
You are a mortgage document extraction system.

Extract the following fields and return ONLY valid JSON:

{{
  "borrower_name": "string or null",
  "borrower_ssn": "string or null",
  "borrower_income": "number or null",
  "co_borrower_name": "string or null",
  "co_borrower_income": "number or null",
  "property_address": "string or null",
  "property_value": "number or null",
  "loan_amount": "number or null",
  "interest_rate": "number or null",
  "loan_type": "string or null"
}}

Document text:
{raw_text}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    content = response.choices[0].message.content.strip()

    # Sometimes GPT returns text before/after JSON; extract JSON using regex
    import re

    match = re.search(r"\{.*\}", content, flags=re.DOTALL)
    if not match:
        raise ValueError(f"LLM did not return valid JSON:\n{content}")

    json_str = match.group(0)
    return json.loads(json_str)


# ---------------------------
# PROCESS PDF
# ---------------------------


def process_pdf(pdf_path: str):
    global structured_document

    raw_text = extract_text_from_pdf(pdf_path)
    structured_document = extract_structured_data(raw_text)
    validated = validate_structured_data(structured_document)
    print(validated)

    print("[Structured Extraction Complete]")
    return validated


# ---------------------------
# QUERY OVER STRUCTURED DATA
# ---------------------------


def query_structured(question: str) -> str:
    print("here in query_structured: ")
    print(question)
    if structured_document is None:
        return "No document has been processed yet."

    prompt = f"""
You are a mortgage underwriting assistant.

Here is structured mortgage application data:

{json.dumps(structured_document, indent=2)}

Answer the following question clearly and concisely:

{question}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )

    return response.choices[0].message.content


def validate_structured_data(data: dict):
    errors = []

    if not data.get("borrower_name"):
        errors.append("Missing borrower name")

    if data.get("loan_amount") is None or data["loan_amount"] <= 0:
        errors.append("Invalid loan amount")

    if data.get("interest_rate") and data["interest_rate"] > 20:
        errors.append("Interest rate unusually high")

    if data.get("borrower_ssn"):
        if not re.match(r"\d{3}-\d{2}-\d{4}", data["borrower_ssn"]):
            errors.append("Invalid SSN format")

    data["validation_errors"] = errors
    data["is_valid"] = len(errors) == 0

    return data
