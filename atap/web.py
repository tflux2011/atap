import os
import logging
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel as PydanticBaseModel, Field, field_validator
from typing import List, Optional

from .prompts.traps import TRAP_PROMPTS
from .cli import resolve_target_model, resolve_control_model, run_audit
from .reporter import AuditReporter

logger = logging.getLogger("atap.web")

app = FastAPI(title="ATAP Token Auditing Dashboard")

# Resolve static directory relative to this file
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

# Upper bounds protect the unauthenticated endpoint from cost-amplification /
# denial-of-service: each run x trap triggers real (paid) provider calls.
MAX_RUNS = 10
MAX_TRAPS = 100

class AuditRequest(PydanticBaseModel):
    target: str = Field(..., min_length=1, max_length=200)
    control: str = Field(..., min_length=1, max_length=200)
    runs: int = Field(..., ge=1, le=MAX_RUNS)
    traps: List[str] = Field(..., min_length=1, max_length=MAX_TRAPS)

    @field_validator("traps")
    @classmethod
    def _clean_traps(cls, value: List[str]) -> List[str]:
        cleaned = [t.strip() for t in value if t and t.strip()]
        if not cleaned:
            raise ValueError("At least one trap id must be provided.")
        return cleaned

@app.get("/")
def read_root():
    """Serves the main dashboard page."""
    index_path = os.path.join(STATIC_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="Frontend static files not found.")
    return FileResponse(index_path)

@app.get("/api/traps")
def get_traps():
    """Lists all available trap prompts."""
    return [
        {
            "id": t.id,
            "category": t.category,
            "prompt": t.prompt,
            "expected_answer_hint": t.expected_answer_hint,
            "constraints": t.constraints
        }
        for t in TRAP_PROMPTS
    ]

@app.post("/api/audit")
def trigger_audit(req: AuditRequest):
    """Runs the audit and returns summary and individual trial details."""
    try:
        target = resolve_target_model(req.target)
        control = resolve_control_model(req.control)
    except Exception as e:
        logger.warning("Model initialization failed: %s", e)
        raise HTTPException(
            status_code=400,
            detail="Failed to initialize one or more models. Check the model names and API credentials.",
        )

    # Resolve traps list
    if len(req.traps) == 1 and req.traps[0] == "all":
        selected_traps = TRAP_PROMPTS
    else:
        selected_traps = [t for t in TRAP_PROMPTS if t.id in req.traps]
        
    if not selected_traps:
        raise HTTPException(status_code=400, detail="No valid traps selected for audit.")

    try:
        # Run audit sessions
        trials = run_audit(target, control, selected_traps, req.runs)
        
        if not trials:
            raise HTTPException(status_code=502, detail="Audit run failed. Zero successful trials completed.")
            
        reporter = AuditReporter(req.target, req.control, trials)
        stats = reporter.compute_summary_stats()
        
        # Write report outputs to disk (reports/ directory)
        output_dir = os.path.join(os.getcwd(), "reports")
        reporter.write_report_files(output_dir)
        
        return {
            "summary": stats,
            "trials": [t.__dict__ for t in trials],
            "non_technical_summary": reporter.generate_non_technical_summary()
        }
    except HTTPException:
        raise
    except Exception:
        logger.exception("Audit execution error")
        raise HTTPException(status_code=500, detail="Audit execution failed due to an internal error.")

@app.get("/api/reports")
def list_reports():
    """Lists files in the reports directory."""
    output_dir = os.path.join(os.getcwd(), "reports")
    if not os.path.exists(output_dir):
        return []
    
    files = []
    for f in os.listdir(output_dir):
        if f.endswith(".json"):
            files.append(f)
    return sorted(files, reverse=True)

# Mount static folder for CSS and JS assets
# check if directory exists before mounting to avoid FastAPI startup crash
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

def main():
    # Auto-reload is a development-only convenience; enable it explicitly via
    # the ATAP_DEV environment variable rather than shipping it as the default.
    dev_reload = os.getenv("ATAP_DEV", "").lower() in ("1", "true", "yes")
    print("Starting ATAP Dashboard server on http://localhost:8000")
    uvicorn.run("atap.web:app", host="127.0.0.1", port=8000, reload=dev_reload)

if __name__ == "__main__":
    main()
