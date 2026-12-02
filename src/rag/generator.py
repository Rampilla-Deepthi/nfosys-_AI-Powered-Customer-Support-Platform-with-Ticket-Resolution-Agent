
import os
import re

from dotenv import load_dotenv
from google import genai

load_dotenv()


def generate_resolution(ticket, retrieved_docs):

    sources = [
        {
            "id": doc["id"],
            "title": doc["title"]
        }
        for doc in retrieved_docs
    ]

    # No retrieved documents: do not call Gemini
    if not retrieved_docs:
        return {
            "response": (
                "No relevant knowledge-base information was found. "
                "Additional investigation by human IT support is required."
            ),
            "steps": [],
            "sources": []
        }

    # Prepare retrieved knowledge for Gemini
    context = ""

    for doc in retrieved_docs:
        context += f"""
Source ID: {doc['id']}
Title: {doc['title']}
Category: {doc['category']}
Relevance Score: {doc['score']:.2f}

Content:
{doc['content']}

-------------------------
"""

    prompt = f"""
You are SupportPilot, an enterprise IT support resolution assistant.

USER TICKET:
{ticket}

RETRIEVED KNOWLEDGE BASE DOCUMENTS:
{context}

TASK:
Generate a clear troubleshooting resolution for the user's ticket.

STRICT RULES:
1. Use ONLY the information provided in the retrieved documents.
2. Do not invent company policies, procedures or technical instructions.
3. Do not introduce steps that are not supported by the documents.
4. Give actionable instructions in logical order.
5. Use simple, professional language.
6. If the retrieved information is insufficient, clearly state that
   additional investigation by human IT support is required.
7. Cite the relevant document IDs in the response.

OUTPUT FORMAT:

Recommended Resolution:

1. First troubleshooting instruction.
2. Second troubleshooting instruction.
3. Continue as required.

Sources: KB document IDs used.

Generate only the resolution. Do not repeat the entire ticket.
"""

    try:

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("Gemini API key not found.")

        client = genai.Client(api_key=api_key)

        result = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        response = result.text.strip()

        if not response:
            raise ValueError("Gemini returned an empty response.")

        # Extract numbered steps for compatibility
        steps = []

        for line in response.splitlines():

            match = re.match(
                r"^\s*\d+[\.\)]\s*(.+)",
                line
            )

            if match:
                steps.append(match.group(1).strip())

        return {
            "response": response,
            "steps": steps,
            "sources": sources
        }

    except Exception as error:

        print("Gemini generation error:", error)

        # Safe knowledge-based fallback
        fallback_steps = []

        for doc in retrieved_docs:

            content = doc["content"]

            if "Troubleshooting Instructions:" not in content:
                continue

            instructions = content.split(
                "Troubleshooting Instructions:", 1
            )[1].strip()

            if re.search(r"\b\d+\.\s+", instructions):
                actions = re.split(
                    r"\s+(?=\d+\.\s+)",
                    instructions
                )
            else:
                actions = re.split(
                    r"(?<=[.!?])\s+",
                    instructions
                )

            for action in actions:
                action = re.sub(
                    r"^\s*\d+\.\s*",
                    "",
                    action.strip()
                )

                if action:
                    fallback_steps.append(action)

        fallback_response = [
            "Recommended Resolution (Knowledge Base Fallback):"
        ]

        for number, step in enumerate(fallback_steps, start=1):
            fallback_response.append(f"{number}. {step}")

        fallback_response.append(
            "If the issue persists, additional investigation "
            "by human IT support is required."
        )

        return {
            "response": "\n".join(fallback_response),
            "steps": fallback_steps,
            "sources": sources
        }
