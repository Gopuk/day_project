import os
import subprocess
import traceback
import requests


def check_environment():
    try:
        import sys
        import pkg_resources

        python_version = sys.version
        deps = sorted([f"{d.key}=={d.version}" for d in pkg_resources.working_set])
        return {"python_version": python_version, "dependencies": deps[:50]}
    except Exception as e:
        return {"error": str(e), "trace": traceback.format_exc()}


def check_api():
    try:
        r = requests.get("http://127.0.0.1:8000/query", params={"prompt": "test"}, timeout=5)
        try:
            body = r.json()
        except Exception:
            body = r.text
        return {"status_code": r.status_code, "response": body}
    except Exception as e:
        return {"error": str(e), "trace": traceback.format_exc()}


def check_rag():
    try:
        # Import inside the function to avoid import-time failures
        from app.rag_engine import build_rag_pipeline

        rag = build_rag_pipeline()
        # Try common call patterns
        try:
            result = rag.run("India Independence Day facts")
        except Exception:
            try:
                result = rag("India Independence Day facts")
            except Exception:
                raise
        return {"pipeline": "chroma", "sample_result": str(result)[:1000]}
    except Exception as e:
        # attempt fallback to SimpleRAG
        try:
            from day_project.rag import SimpleRAG

            simple = SimpleRAG()
            result = simple.query("India Independence Day facts")
            return {"pipeline": "simple_rag", "sample_result": str(result)[:1000]}
        except Exception:
            return {"error": str(e), "trace": traceback.format_exc()}


def check_agent():
    try:
        from app.agent import query_history

        result = query_history("Explain India’s independence timeline")
        return {"agent_output": str(result)[:1000]}
    except Exception as e:
        return {"error": str(e), "trace": traceback.format_exc()}


def check_azure():
    return {
        "AZURE_OPENAI_ENDPOINT": os.getenv("AZURE_OPENAI_ENDPOINT") or "missing",
        "AZURE_OPENAI_KEY": "set" if os.getenv("AZURE_OPENAI_KEY") else "missing",
        "OPENAI_API_KEY": "set" if os.getenv("OPENAI_API_KEY") else "missing",
    }


def check_docker():
    try:
        out = subprocess.check_output(["docker", "ps", "--format", "{{.ID}} {{.Names}} {{.Image}}"], stderr=subprocess.STDOUT, text=True)
        return {"docker_ps": out}
    except Exception as e:
        return {"error": str(e), "trace": traceback.format_exc()}


def check_cli():
    try:
        out = subprocess.check_output([os.sys.executable, "-m", "day_project.cli"], stderr=subprocess.STDOUT, text=True, timeout=30)
        return {"cli_output": out[:1000]}
    except Exception as e:
        return {"error": str(e), "trace": traceback.format_exc()}


def run_full_check():
    return {
        "Environment": check_environment(),
        "API": check_api(),
        "RAG": check_rag(),
        "Agent": check_agent(),
        "Azure": check_azure(),
        "Docker": check_docker(),
        "CLI": check_cli(),
    }
