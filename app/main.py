from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

templates = Jinja2Templates(directory="app/templates")

from .agent import HistoricalAgent
from .audit import perform_system_audit, generate_system_report


app = FastAPI(title="Day Project — Historical AI Portal")


class GenerateRequest(BaseModel):
    topic: str
    visual_style: str | None = None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/query")
def get_answer(prompt: str):
    try:
        from app.agent import query_history
        return {"response": query_history(prompt)}
    except Exception as e:
        return {"error": str(e)}


@app.get("/portal", response_class=HTMLResponse)
def portal(request: Request):
    facts = []
    articles = []
    pipeline_used = "none"

    # Prefer Chroma/LangChain pipeline; fall back to local SimpleRAG
    try:
        from app.rag_engine import build_rag_pipeline

        rag = build_rag_pipeline()
        try:
            raw = rag.run("India Independence Day facts")
        except Exception:
            raw = rag("India Independence Day facts")
        pipeline_used = "chroma"
    except Exception:
        try:
            from day_project.rag import SimpleRAG

            simple = SimpleRAG()
            raw = simple.query("India Independence Day facts")
            pipeline_used = "simple_rag"
        except Exception:
            raw = None
            pipeline_used = "none"

    # Normalize raw output into list of dicts with title/body for template
    if raw is None:
        facts = [
            {"title": "India gained independence (1947)", "body": "India became independent from British rule on 15 August 1947."},
            {"title": "Nehru's 'Tryst with Destiny'", "body": "Jawaharlal Nehru delivered the 'Tryst with Destiny' speech at midnight."},
            {"title": "Partition and migration", "body": "Partition resulted in mass migration and communal violence in 1947–48."},
        ]
    else:
        if isinstance(raw, str):
            lines = [l.strip() for l in raw.splitlines() if l.strip()]
            if lines:
                facts = [{"title": (l[:80] + "...") if len(l) > 80 else l, "body": l} for l in lines]
            else:
                facts = [{"title": "Result", "body": raw}]
        elif isinstance(raw, (list, tuple)):
            # attempt to map list items to title/body
            facts = []
            for item in raw:
                s = str(item)
                facts.append({"title": (s[:80] + "...") if len(s) > 80 else s, "body": s})
        else:
            s = str(raw)
            facts = [{"title": (s[:80] + "...") if len(s) > 80 else s, "body": s}]

    # Example articles (static for now)
    articles = [
        {"title": "AI Holography — Visualizing Industry Trends", "image": "https://ts3.mm.bing.net/th?id=OIP.CcX28gHKJhLtJYjOqE70pQHaE8"},
        {"title": "Generative AI in Historical Storytelling", "image": "https://ts1.mm.bing.net/th?id=OIP.eVbLvYeSELnYWOeFWPICQgHaE8"},
    ]

    context = {
        "request": request,
        "hero": {"title": "Freedom at Midnight — India’s Independence & AI Futures", "tagline": "Blending verified history with AI storytelling"},
        "facts": facts,
        "articles": articles,
        "pipeline_used": pipeline_used,
    }

    # Render template manually to avoid passing large context as Jinja 'globals'
    template = templates.env.get_template("portal.html")
    html = template.render(**context)
    from fastapi.responses import HTMLResponse
    return HTMLResponse(content=html, status_code=200)


@app.post("/generate")
async def generate(req: GenerateRequest):
    agent = HistoricalAgent()
    try:
        result = agent.generate_historical_result(req.topic, visual_style=req.visual_style)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/audit")
def audit():
    return perform_system_audit()


@app.get("/system-check")
def system_check():
    return generate_system_report()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
