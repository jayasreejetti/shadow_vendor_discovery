"""
Pydantic models for Shadow Vendor Discovery.

These are the data contracts. Every service function below takes/returns
these shapes, so swapping a stub implementation for a real one later
(real mailbox pull, real MCA/GST scraper call) means changing the inside
of a function -- not the function signature, and not anything in routers.py.
"""

from __future__ import annotations
from datetime import date, datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Input: emails
# ---------------------------------------------------------------------------



class VendorCategory(str, Enum):
    VENDOR = "vendor"
    RECRUITMENT = "recruitment"
    LEARNING = "learning"
    COMMUNITY = "community"
    IDENTITY = "identity"
    MARKETING = "marketing"
    UNKNOWN = "unknown"


class ClassificationResult(BaseModel):

    candidate: CandidateVendor

    is_vendor: bool

    category: VendorCategory

    confidence: float

    reason: str

    approved: bool = False

    approved_vendor_name: str | None = None

    match_reason: str | None = None

    shadow_vendor: bool = False

    risk: str | None = None

    risk_score: int = 0

class IMAPDiscoveryRequest(BaseModel):
    host: str
    email_id: str
    password: str
    limit: int = 100
class EmailRecord(BaseModel):
    """One email, as you'd get from a Gmail/Outlook API pull or an export.

    Today this is fed from a JSON fixture. Later, the same shape can be
    populated by a real Gmail/Graph API connector -- nothing downstream
    needs to change.
    """
    message_id: str
    sender: str = Field(..., description="Full sender email address")
    sender_domain: str = Field(..., description="Domain part of sender, lowercased")
    recipient: str
    subject: str
    body: str
    date: datetime


# ---------------------------------------------------------------------------
# Approved vendor master list
# ---------------------------------------------------------------------------

class ApprovedVendor(BaseModel):
    vendor_name: str
    cin: Optional[str] = None
    gstin: Optional[str] = None
    domain: Optional[str] = Field(None, description="Known email domain(s) for this vendor")


# ---------------------------------------------------------------------------
# Candidate vendor extraction (Step 1 -> 2: emails -> candidate entities)
# ---------------------------------------------------------------------------

class VendorSignal(str, Enum):
    """Why this sender domain was flagged as vendor-like."""
    INVOICE_KEYWORD = "invoice_keyword"
    PO_KEYWORD = "po_keyword"
    PAYMENT_TERMS = "payment_terms"
    GSTIN_MENTIONED = "gstin_mentioned"
    RECURRING_SENDER = "recurring_sender"


class CandidateVendor(BaseModel):
    """An entity extracted from email traffic that *looks* like a vendor.

    This is pre-classification: it hasn't yet been checked against the
    master list. That happens in the next stage.
    """
    candidate_name: str
    domain: str
    email_count: int
    first_seen: datetime
    last_seen: datetime
    sample_senders: list[str]
    signals: list[VendorSignal]
    extracted_gstin: Optional[str] = None

# ---------------------------------------------------------------------------
# Classification (Step 2 -> 3: candidate -> approved / shadow)
# ---------------------------------------------------------------------------

class VendorStatus(str, Enum):
    APPROVED = "approved"
    SHADOW = "shadow"


class ClassifiedVendor(BaseModel):
    candidate: CandidateVendor
    status: VendorStatus
    matched_approved_vendor: Optional[ApprovedVendor] = None
    match_reason: Optional[str] = None


# ---------------------------------------------------------------------------
# Entity resolution (Step 3 -> 4: shadow vendor -> CIN/GSTIN)
# ---------------------------------------------------------------------------

class ResolutionConfidence(str, Enum):
    HIGH = "high"          # auto-accepted
    MEDIUM = "medium"      # surfaced for analyst confirmation
    LOW = "low"            # no usable match, needs manual entry
    UNRESOLVED = "unresolved"


class EntityResolutionResult(BaseModel):
    candidate_name: str
    domain: str
    resolved_cin: Optional[str] = None
    resolved_gstin: Optional[str] = None
    resolved_legal_name: Optional[str] = None
    confidence: ResolutionConfidence
    match_score: float = Field(..., ge=0, le=1)


# ---------------------------------------------------------------------------
# Risk scoring (Step 4 -> 5: CIN/GSTIN -> risk profile)
# ---------------------------------------------------------------------------

class RiskFlag(BaseModel):
    code: str               # e.g. "DIRECTOR_OVERLAP", "ACTIVE_COURT_CASE"
    label: str               # human readable, shown in UI
    severity: str            # "low" | "medium" | "high"
    detail: str


class RiskProfile(BaseModel):
    cin: Optional[str] = None
    gstin: Optional[str] = None
    legal_name: Optional[str] = None
    risk_score: int = Field(..., ge=0, le=100)
    flags: list[RiskFlag]
    mca_status: Optional[str] = None
    gst_status: Optional[str] = None
    source: str = Field(..., description="'stub' today; 'live' once wired to real scrapers")
    scored_at: datetime


# ---------------------------------------------------------------------------
# Final output row (what the dashboard / API consumer actually sees)
# ---------------------------------------------------------------------------

class ShadowVendorResult(BaseModel):
    candidate_name: str
    domain: str
    email_count: int
    first_seen: datetime
    last_seen: datetime
    signals: list[VendorSignal]
    resolution: EntityResolutionResult
    risk_profile: Optional[RiskProfile] = None
    analyst_action: Optional[str] = None   # "onboard" | "flag" | "dismiss" | None


class DiscoveryRunSummary(BaseModel):
    run_id: str
    emails_scanned: int
    candidate_vendors: int
    approved_count: int
    shadow_count: int
    high_risk_count: int
    started_at: datetime
    completed_at: datetime


class DiscoveryRunResult(BaseModel):
    summary: DiscoveryRunSummary
    shadow_vendors: list[ShadowVendorResult]


# ---------------------------------------------------------------------------
# Analyst decision (audit trail)
# ---------------------------------------------------------------------------

class AnalystActionRequest(BaseModel):
    domain: str
    action: str = Field(..., description="onboard | flag | dismiss")
    note: Optional[str] = None
    actor: str = Field(..., description="Analyst user id / email, for audit trail")


class AnalystActionRecord(BaseModel):
    id: int
    run_id: str
    domain: str
    action: str
    note: Optional[str]
    actor: str
    created_at: datetime