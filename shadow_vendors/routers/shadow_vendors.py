"""
Shadow Vendor Discovery router.

Mount this into your existing FastAPI app with:

    from shadow_vendors.routers import shadow_vendors
    app.include_router(shadow_vendors.router, prefix="/shadow-vendors", tags=["shadow-vendors"])

Endpoints:
  POST /shadow-vendors/discover        run discovery over an uploaded email JSON
                                        (or the bundled sample data if none given)
  GET  /shadow-vendors/runs            list past runs
  GET  /shadow-vendors/runs/{run_id}   fetch a specific run's full result
  POST /shadow-vendors/runs/{run_id}/actions   record an analyst decision (onboard/flag/dismiss)
  GET  /shadow-vendors/runs/{run_id}/actions   list analyst decisions for a run (audit trail)
"""

from __future__ import annotations
import json
from pathlib import Path
from shadow_vendors.repositories.approved_vendor_repository import (
    load_approved_vendors,
) 
from fastapi import APIRouter, HTTPException, UploadFile, File

from shadow_vendors.models.schemas import (
    EmailRecord, ApprovedVendor, DiscoveryRunResult,
    AnalystActionRequest, AnalystActionRecord,
)
from shadow_vendors.services.pipeline import run_discovery
from shadow_vendors.services import storage
from shadow_vendors.models.schemas import (
    EmailRecord,
    ApprovedVendor,
    DiscoveryRunResult,
    AnalystActionRequest,
    AnalystActionRecord,
    IMAPDiscoveryRequest,
)
from shadow_vendors.connectors.loader import EmailLoader, EmailSource
router = APIRouter()

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load_sample_emails() -> list[EmailRecord]:
    raw = json.loads((DATA_DIR / "sample_emails.json").read_text())
    return [EmailRecord(**r) for r in raw]





# DB init is idempotent (CREATE TABLE IF NOT EXISTS), so it's safe to run
# at import time rather than wiring a lifespan handler for this prototype.
# If this router is mounted into an app that already manages lifespan
# startup, call storage.init_db() from that lifespan function instead.
storage.init_db()


@router.post("/discover-imap", response_model=DiscoveryRunResult)
async def discover_imap(request: IMAPDiscoveryRequest):

    try:
        emails = EmailLoader.load(
            source=EmailSource.IMAP,
            host=request.host,
            email_id=request.email_id,
            password=request.password,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch emails: {exc}",
        )

  

    approved_vendors = load_approved_vendors()
    result = run_discovery(emails, approved_vendors)

    storage.save_run(result)

    return result

@router.get("/runs")
def list_runs():
    return storage.list_runs()


@router.get("/runs/{run_id}", response_model=DiscoveryRunResult)
def get_run(run_id: str):
    result = storage.get_run(run_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return result


@router.post("/runs/{run_id}/actions", response_model=AnalystActionRecord)
def record_action(run_id: str, action: AnalystActionRequest):
    if storage.get_run(run_id) is None:
        raise HTTPException(status_code=404, detail="Run not found")
    if action.action not in {"onboard", "flag", "dismiss"}:
        raise HTTPException(status_code=400, detail="action must be one of: onboard, flag, dismiss")
    return storage.record_analyst_action(run_id, action)


@router.get("/runs/{run_id}/actions", response_model=list[AnalystActionRecord])
def get_actions(run_id: str):
    if storage.get_run(run_id) is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return storage.list_actions_for_run(run_id)