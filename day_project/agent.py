from typing import Optional
from .azure_integration import get_client, azure_credentials_available, LLM_MODEL


class SimpleAgent:
    def __init__(self):
        self.client = get_client()

    def answer_with_rag(self, prompt: str, retrieved_texts: list):
        # Compose a context and call the LLM via Azure client if available.
        system_prompt = "You are an assistant that answers questions using the provided historical facts. Be concise."
        context = "\n\n".join(retrieved_texts)
        full_prompt = system_prompt + "\n\nContext:\n" + context + "\n\nQuestion:\n" + prompt
        if self.client:
            try:
                resp = self.client.get_completions(engine=LLM_MODEL, prompt=full_prompt, max_tokens=512)
                # azure.ai.openai responses vary by SDK; this is a placeholder
                return resp.choices[0].text
            except Exception as e:
                return f"LLM call failed: {e}"
        # fallback deterministic answer
        return "\n".join(retrieved_texts[:3])


if __name__ == "__main__":
    agent = SimpleAgent()
    print("Agent ready; azure creds:", azure_credentials_available())
