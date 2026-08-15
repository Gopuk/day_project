import os
from dotenv import load_dotenv

load_dotenv()

AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")


def azure_credentials_available() -> bool:
    return bool(AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_KEY)


# Placeholder helper: create and return a configured client for Azure OpenAI or OpenAI.
# Keep secrets out of code and read from env vars or Key Vault in production.

def get_client():
    try:
        from azure.ai.openai import OpenAIClient
        from azure.core.credentials import AzureKeyCredential
    except Exception:
        return None
    if azure_credentials_available():
        client = OpenAIClient(endpoint=AZURE_OPENAI_ENDPOINT, credential=AzureKeyCredential(AZURE_OPENAI_KEY))
        return client
    return None


if __name__ == "__main__":
    print("Azure creds available:", azure_credentials_available())
