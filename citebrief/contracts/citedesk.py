"""Citedesk inquiries (BRIEF-20). Names and values match citedesk/docs/BACKEND_SCHEMA.md."""

from typing import Literal

from pydantic import AwareDatetime

from citebrief.contracts.base import Contract, SourceFile

InquiryStatus = Literal[
    "received",
    "screened",
    "classified",
    "routed",
    "drafted",
    "needs_review",
    "escalated",
    "approved",
    "rejected",
    "exported",
    "resolved",
    "archived",
    "failed",
]
Urgency = Literal["low", "normal", "high", "urgent"]
EscalationReason = Literal[
    "HEALTH_SAFETY",
    "COMPLAINT",
    "REFUND_OR_DISPUTE",
    "LEGAL_THREAT",
    "POLICY_EXCEPTION_REQUEST",
    "INJECTION_SUSPECTED",
    "LOW_CONFIDENCE",
    "NOT_IN_KNOWLEDGE_BASE",
    "UNVERIFIED_FIGURE",
    "MANUAL",
]

# Q-01: Citedesk sends nothing; an approved or exported reply counts as replied.
REPLIED: frozenset[InquiryStatus] = frozenset({"approved", "exported"})
# Closed with no reply needed: handled outside the tool, spam, or duplicate.
CLOSED: frozenset[InquiryStatus] = frozenset({"resolved", "archived"})


class Inquiry(Contract):
    id: str
    received_at: AwareDatetime
    status: InquiryStatus
    urgency: Urgency | None
    escalation_reasons: list[EscalationReason]  # unresolved escalations only
    safety_patterns: list[str]  # emergency pattern names found in the text (Q-04)
    text: str  # subject and body; untrusted


class CitedeskFile(SourceFile):
    source: Literal["citedesk"]
    inquiries: list[Inquiry]
