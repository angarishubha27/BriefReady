
from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)


def analyse_request(text):
    original = text.strip()
    lower = original.lower()

    if not original:
        return {"error": "Please enter a project request."}

    # Requirements explicitly mentioned by the client
    confirmed = []

    patterns = {
        "Website": r"\bwebsite\b|\bweb site\b",
        "E-commerce / shopping": r"\be-?commerce\b|\bshopping\b",
        "Product pages": r"\bproduct pages?\b",
        "Login / registration": r"\blogin\b|\bsign.?up\b|\bregistration\b",
        "Online payment": r"\bpayment\b|\bcheckout\b",
        "Mobile application": r"\bmobile app\b|\bandroid app\b|\bios app\b",
        "Dashboard": r"\bdashboard\b",
    }

    for label, pattern in patterns.items():
        if re.search(pattern, lower):
            confirmed.append(label)

    # Vague words and phrases
    vague_terms = [
        "modern", "attractive", "beautiful",
        "user-friendly", "simple", "quickly",
        "asap", "easy", "best", "professional"
    ]

    unclear = [
        word for word in vague_terms
        if re.search(r"\b" + re.escape(word) + r"\b", lower)
    ]

    # Missing details
    missing = []

    if not re.search(r"\b\d+\s+pages?\b", lower):
        missing.append({
            "field": "Number of pages",
            "question": "How many pages are required?"
        })

    if not any(word in lower for word in [
        "customer", "customers", "students",
        "business owners", "users", "audience"
    ]):
        missing.append({
            "field": "Target audience",
            "question": "Who will use this product?"
        })

    if not any(word in lower for word in [
        "deadline", "by ", "within", "days",
        "weeks", "months", "january", "february",
        "march", "april", "may", "june",
        "july", "august", "september",
        "october", "november", "december"
    ]):
        missing.append({
            "field": "Deadline",
            "question": "What is the expected completion date?"
        })

    if not any(word in lower for word in [
        "content", "images", "text", "logo"
    ]):
        missing.append({
            "field": "Content and assets",
            "question": "Who will provide images, text and logo?"
        })

    if not any(word in lower for word in [
        "colour", "color", "design reference",
        "brand", "theme", "style"
    ]):
        missing.append({
            "field": "Design preferences",
            "question": "Do you have a preferred design or reference?"
        })

    if "payment" not in lower and "checkout" not in lower:
        missing.append({
            "field": "Payment requirements",
            "question": "Do you need an online payment option?"
        })

    questions = [
        item["question"] for item in missing
    ]

    questions += [
        f"What exactly do you mean by '{word}'?"
        for word in unclear
    ]

    brief = f"""
PROJECT BRIEF

Original request:
{original}

Confirmed requirements:
{', '.join(confirmed) if confirmed else 'No specific requirements identified.'}

Unclear terms:
{', '.join(unclear) if unclear else 'No obvious vague terms identified.'}

Information requiring confirmation:
{', '.join(item['field'] for item in missing) if missing else 'No missing fields identified by the current checks.'}

Note: Unconfirmed details must be clarified with the client.
"""

    return {
        "confirmed": confirmed,
        "unclear": unclear,
        "missing": missing,
        "questions": questions,
        "brief": brief
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}
    text = data.get("request", "")

    result = analyse_request(text)

    if "error" in result:
        return jsonify(result), 400

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)
