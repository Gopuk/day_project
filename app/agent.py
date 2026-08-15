from .rag_engine import retrieve_facts
from dotenv import load_dotenv
import os
from typing import Dict

load_dotenv()

BASE_PROMPT = """
You are an AI historian and data storyteller.
Generate a verified, factual summary of {topic} using reliable sources.
Blend the facts with creative narration and modern AI visualization trends.
Include:
1. Key historical events and dates.
2. Verified quotes or speeches (max 2 lines verbatim).
3. Cultural and social impact.
4. A futuristic interpretation (AI + data visualization style).
Output format:
- Title
- Timeline summary
- Verified facts
- AI-mixed narrative
- Suggested visual theme
"""


def run_local_openai(prompt: str) -> str:
    # lightweight OpenAI call using the openai package if available
    try:
        import openai
        key = os.getenv("OPENAI_API_KEY")
        if not key:
            return "No OPENAI_API_KEY configured."
        openai.api_key = key
        resp = openai.ChatCompletion.create(
            model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800,
            temperature=0.6,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"LLM call failed: {e}"


class HistoricalAgent:
    def __init__(self):
        self.azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")

    def generate_historical_result(self, topic: str, visual_style: str | None = None) -> Dict:
        facts = retrieve_facts(topic)
        prompt = BASE_PROMPT.format(topic=topic) + "\nFacts:\n" + facts
        if visual_style:
            prompt += f"\nVisual style guidance: {visual_style}\n"

        # Prefer OpenAI key locally; Azure client integration can be added here.
        text = run_local_openai(prompt)

        # Compose result bundle
        result = {
            "topic": topic,
            "title": f"{topic} — Historical Summary",
            "facts": facts,
            "narrative": text,
            "visual_prompt": visual_style or f"Digital timeline of {topic} blending realism and holographic AI motifs",
            "tags": ["AIHistory", "RAG", "DataStorytelling"],
        }
        return result
