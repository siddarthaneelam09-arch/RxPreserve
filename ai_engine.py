
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2"


def generate_ai_response(prompt):
    """Send a prompt to the local Ollama AI."""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False
            },
            timeout=180
        )

        response.raise_for_status()

        result = response.json()
        return result.get("response", "No response generated.")

    except requests.exceptions.ConnectionError:
        return "Ollama is not running. Please start Ollama."

    except requests.exceptions.Timeout:
        return "AI request timed out. Please try again."

    except requests.exceptions.RequestException as error:
        return f"Ollama API error: {error}"


def generate_medical_summary(patient_data, medical_history):
    """Generate a summary of the supplied medical records."""

    prompt = f"""
You are a medical record organization assistant.

Summarize the following synthetic patient information
in simple and clear language.

Patient information:
{patient_data}

Medical history:
{medical_history}

Organize the summary into:
1. Patient overview
2. Recorded medical conditions
3. Medication history
4. Important timeline events

Do not diagnose diseases or recommend treatment.
Mention when information is missing.
"""

    return generate_ai_response(prompt)


def summarize_medical_report(report_text):
    """Summarize extracted text from a medical report."""

    prompt = f"""
You are a medical document summarization assistant.

Summarize the following medical report in simple language.

Report:
{report_text}

Include:
1. Report overview
2. Important recorded values or findings
3. Mentioned conditions
4. Important observations

Do not diagnose or recommend treatment.
Do not invent missing information.
"""

    return generate_ai_response(prompt)
