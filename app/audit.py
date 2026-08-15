import sys
import importlib
import json
import subprocess
from typing import Dict

from .rag_engine import retrieve_facts
from .agent import run_local_openai

# azure_integration is optional in some environments; provide a fallback
try:
    from .azure_integration import azure_credentials_available
except Exception:
    def azure_credentials_available():
        return False


EXECUTION_CHECK_PROMPT = """
You are an AI system auditor and DevOps validator.
Perform a full execution check of the project pipeline:
1. Verify Python environment and dependencies.
2. Confirm FastAPI endpoints respond correctly.
3. Validate RAG pipeline retrieval accuracy.
4. Check Azure OpenAI and Key Vault connectivity.
5. Test Docker container health and logs.
6. Ensure generated outputs (text + visuals) match verified facts.

Return a structured report:
- Environment status
- API health
- Data retrieval integrity
- AI generation accuracy
- Deployment readiness
- Suggested optimizations
"""


def _check_packages(packages: list) -> Dict:
    results = {}
    for pkg in packages:
        try:
            mod = importlib.import_module(pkg)
            ver = getattr(mod, "__version__", None) or getattr(mod, "version", None)
            results[pkg] = {"installed": True, "version": str(ver) if ver else "unknown"}
        except Exception:
            results[pkg] = {"installed": False, "version": None}
    return results


def _docker_status() -> Dict:
    try:
        proc = subprocess.run(["docker", "ps"], capture_output=True, text=True, timeout=5)
        if proc.returncode == 0:
            return {"docker_available": True, "containers": proc.stdout[:2000]}
        return {"docker_available": False, "error": proc.stderr}
    except Exception as e:
        return {"docker_available": False, "error": str(e)}


def perform_system_audit() -> Dict:
    # Environment
    python_version = sys.version
    packages = [
        "fastapi",
        "uvicorn",
        "langchain",
        "chromadb",
        "openai",
        "sentence_transformers",
    ]
    pkg_status = _check_packages(packages)

    # API health - simple local assertion (external network calls avoided)
    api_health = {"health_endpoint": "/health", "status": "unknown", "note": "Call this endpoint externally to verify runtime"}

    # Data retrieval check
    sample_topic = "India independence"
    facts_blob = retrieve_facts(sample_topic)
    data_checks = {
        "sample_topic": sample_topic,
        "retrieved_length": len(facts_blob) if isinstance(facts_blob, str) else 0,
        "contains_1947": "1947" in (facts_blob or ""),
        "contains_independence": "independence" in (facts_blob or "").lower(),
    }

    # Azure check
    azure_ok = azure_credentials_available()
    azure_status = {"azure_credentials_present": azure_ok}

    # Docker
    docker = _docker_status()

    findings = {
        "python_version": python_version,
        "packages": pkg_status,
        "api_health": api_health,
        "data_retrieval": data_checks,
        "azure": azure_status,
        "docker": docker,
    }

    # Compose prompt for LLM summarization
    prompt = EXECUTION_CHECK_PROMPT + "\n\nFindings:\n" + json.dumps(findings, indent=2)
    llm_report = run_local_openai(prompt)

    return {"findings": findings, "llm_report": llm_report}


def generate_system_report() -> Dict:
    """Run the system audit and return a structured, multi-section report."""
    audit = perform_system_audit()
    findings = audit.get("findings", {})

    # Environment status
    python_version = findings.get("python_version", "unknown")
    pkgs = findings.get("packages", {})
    total_pkgs = len(pkgs)
    installed_pkgs = sum(1 for v in pkgs.values() if v.get("installed"))
    env_status = f"Python {python_version.split()[0]}, {installed_pkgs}/{total_pkgs} core packages installed"

    # API health - attempt internal calls where possible
    api_health = {}
    try:
        from fastapi.testclient import TestClient
        from .main import app as fastapi_app
        client = TestClient(fastapi_app)
        h = client.get("/health")
        api_health["/health"] = h.status_code
        a = client.post("/audit")
        api_health["/audit"] = a.status_code
        # try a lightweight generate call (may fail if LLM deps / keys missing)
        try:
            g = client.post("/generate", json={"topic": "India Independence", "visual_style": None})
            api_health["/generate"] = g.status_code
        except Exception as e:
            api_health["/generate"] = f"error: {e}"
    except Exception as e:
        api_health["error"] = str(e)

    # RAG accuracy
    data_retrieval = findings.get("data_retrieval", {})
    rag_accuracy = {
        "retrieved_length": data_retrieval.get("retrieved_length"),
        "contains_1947": data_retrieval.get("contains_1947"),
        "contains_independence": data_retrieval.get("contains_independence"),
    }

    # Agent orchestration
    agent_orchestration = {"llm_report_present": bool(audit.get("llm_report"))}

    # Azure connectivity
    azure = findings.get("azure", {})

    # Docker
    docker = findings.get("docker", {})

    # CLI execution
    try:
        import subprocess, sys
        proc = subprocess.run([sys.executable, "-m", "day_project.cli"], capture_output=True, text=True, timeout=20)
        cli_ok = proc.returncode == 0
        cli_output = proc.stdout.strip()
    except Exception as e:
        cli_ok = False
        cli_output = str(e)

    report = {
        "Environment status": env_status,
        "API health": api_health,
        "RAG accuracy": rag_accuracy,
        "Agent orchestration": agent_orchestration,
        "Azure connectivity": azure,
        "Docker deployment": docker,
        "CLI execution": {"ok": cli_ok, "output": cli_output},
        "Suggested optimizations": [
            "Add unit tests for RAG pipeline",
            "Enable persistent vector DB (Azure Cognitive Search)",
            "Integrate CI/CD workflow for automated builds"
        ],
    }

    return report
