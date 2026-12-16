
import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None


def analyze_complaint(title, description, location):
    if not client:
        raise RuntimeError("Gemini API key is not configured.")

    prompt = f"""
    You are CityPulse AI, an AI-powered civic complaint analysis system.

    Analyze the following citizen complaint.

    Title: {title}
    Description: {description}
    Location: {location}

    Return ONLY valid JSON in this exact format:
    {{
        "category": "Roads, Water, Electricity, Sanitation, Drainage, Public Safety, or Other",
        "severity": "Low, Medium, High, or Critical",
        "priority": "Low, Medium, High, or Urgent",
        "analysis": "Brief explanation of the classification",
        "recommended_action": "Suggested action for the concerned department"
    }}

    Base your assessment only on the information provided.
    Do not invent facts.
    If information is insufficient, explain the uncertainty.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = json.loads(response.text)

    allowed_severities = ["Low", "Medium", "High", "Critical"]
    allowed_priorities = ["Low", "Medium", "High", "Urgent"]
    allowed_categories = [
        "Roads", "Water", "Electricity", "Sanitation",
        "Drainage", "Public Safety", "Other"
    ]

    if result.get("severity") not in allowed_severities:
        raise ValueError("Invalid severity returned by AI.")

    if result.get("priority") not in allowed_priorities:
        raise ValueError("Invalid priority returned by AI.")

    if result.get("category") not in allowed_categories:
        raise ValueError("Invalid category returned by AI.")

    if not isinstance(result.get("analysis"), str):
        raise ValueError("Invalid AI analysis.")

    if not isinstance(result.get("recommended_action"), str):
        raise ValueError("Invalid recommended action.")

    return result


def generate_city_report(complaints):
    if not client:
        raise RuntimeError("Gemini API key is not configured.")

    summary = []

    for complaint in complaints:
        summary.append({
            "category": complaint["category"],
            "severity": complaint["severity"],
            "priority": complaint["priority"],
            "status": complaint["status"],
            "location": complaint["location"]
        })

    prompt = f"""
    You are CityPulse AI, a civic intelligence assistant.

    Analyze this complaint dataset:
    {json.dumps(summary, indent=2)}

    Generate a concise city report in valid JSON:
    {{
        "overview": "Overall summary",
        "major_issues": ["Issue 1", "Issue 2"],
        "priority_areas": ["Area 1", "Area 2"],
        "recommendations": ["Recommendation 1", "Recommendation 2"]
    }}

    Base all insights only on the provided data.
    Do not invent statistics or claim trends without sufficient data.
    Return only valid JSON.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return json.loads(response.text)
