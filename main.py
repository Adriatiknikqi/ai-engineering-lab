
import json
import requests
import time
from jsonschema import validate, ValidationError
from decimal import Decimal


def validate_order(data, schema):
    # Validate the response structure
    try:
        validate(instance=data, schema=schema)
    except ValidationError:
        return "Validation failed: Invalid structure"

    quantity = data["quantity"]
    unit_price = data["unit_price"]
    total = data["total"]

    # Validate business rules
    if quantity is not None and quantity <= 0:
        return "Validation failed: Invalid quantity"

    if unit_price is not None and unit_price < 0:
        return "Validation failed: Invalid price"

    # Handle missing information
    if quantity is None or unit_price is None:
        if total is not None:
            return "Validation failed: Unexpected total"

        return "Review required: Missing information"

    # Calculate the total independently
    calculated_total = Decimal(str(quantity)) * Decimal(str(unit_price))

    if total is None or calculated_total != Decimal(str(total)):
        return "Validation failed: Incorrect total"

    if not data["customer"] or not data["product"]:
        return "Review required: Missing information"

    return "Validation successful"



customer_request = """
Michael wants to purchase 10 monitors
for -150 euros each.
"""

prompt = f"""
You are a data extraction assistant.

Extract information from the customer request
and return only a valid JSON object.

Rules:
1. Never invent information.
2. If information is missing, return null.
3. One dozen means 12 items.
4. Convert written quantities into numbers.
5. If quantity or unit_price is missing,
   total must be null.
6. Otherwise, calculate total as quantity
   multiplied by unit_price.

Example 1:

Input:
Anna wants four phones for 100 euros each.

Output:
{{
    "customer": "Anna",
    "product": "phones",
    "quantity": 4,
    "unit_price": 100,
    "total": 400
}}

Example 2:

Input:
Mark wants seven printers.

Output:
{{
    "customer": "Mark",
    "product": "printers",
    "quantity": 7,
    "unit_price": null,
    "total": null
}}

Example 3:

Input:
Emma wants three dozen pens for 2 euros each.

Output:
{{
    "customer": "Emma",
    "product": "pens",
    "quantity": 36,
    "unit_price": 2,
    "total": 72
}}

Customer request:
{customer_request}
"""

# Ollama API endpoint
url = "http://localhost:11434/api/generate"

schema = {
    "type": "object",
    "properties": {
        "customer": {"type": ["string", "null"]},
        "product": {"type": ["string", "null"]},
        "quantity": {"type": ["integer", "null"]},
        "unit_price": {"type": ["number", "null"]},
        "total": {"type": ["number", "null"]}
    },
    "required": [
        "customer",
        "product",
        "quantity",
        "unit_price",
        "total"
    ],
    "additionalProperties": False
}

# Request body
payload = {
    "model": "qwen2.5:1.5b",
    "prompt": prompt,
    "stream": False,
    "format": schema,
    "options": {
        "temperature": 0
    }
}

# Send HTTP request
start_time = time.perf_counter()

response = requests.post(url, json=payload, timeout=180)
response.raise_for_status()

end_time = time.perf_counter()

elapsed_time = end_time - start_time

# Extract the AI-generated response
ai_response = response.json()["response"]

# Convert JSON into a Python dictionary
data = json.loads(ai_response)

# print(json.dumps(data, indent=4))
# print(f"Response time: {elapsed_time:.2f} seconds")

result = validate_order(data, schema)

print(result)
