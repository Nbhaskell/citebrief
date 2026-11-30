"""Citebook bookings, holds, and the staff queue (BRIEF-21).

Names and values match citebook/docs/BACKEND_SCHEMA.md. Customer name, phone, email, and address are
not part of the contract: the brief shows the service area only.
"""

from typing import Literal

from pydantic import AwareDatetime

from citebrief.contracts.base import Contract, SourceFile

BookingStatus = Literal["held", "confirmed", "cancelled", "completed", "no_show", "expired"]
ActionType = Literal[
    "hold_create", "reschedule", "cancellation", "refund_request", "policy_exception", "handoff"
]
ActionStatus = Literal[
    "proposed",
    "customer_confirmed",
    "pending_staff",
    "approved",
    "rejected",
    "executed",
    "expired",
    "withdrawn",
    "failed",
]
EscalationReason = Literal[
    "CUSTOMER_ASKED_FOR_PERSON",
    "EMERGENCY",
    "REFUND",
    "LATE_CANCELLATION",
    "LATE_RESCHEDULE",
    "POLICY_EXCEPTION",
    "OUT_OF_SERVICE_AREA",
    "NOT_IN_KNOWLEDGE_BASE",
    "VERIFICATION_FAILED",
    "REPEATED_GATE_BLOCKS",
    "REPLY_CHECK_FAILED",
    "SUSPICIOUS_INPUT",
    "MODEL_UNAVAILABLE",
]

# Actions that still wait for someone. A pending_staff action is the staff queue.
OPEN_ACTIONS: frozenset[ActionStatus] = frozenset(
    {"proposed", "customer_confirmed", "pending_staff"}
)


class Booking(Contract):
    reference: str  # CB-XXXXXX
    service_name: str
    area: str | None  # from the customer ZIP code; None outside the service area
    status: BookingStatus
    starts_at: AwareDatetime | None  # slot start; None when the slot was released
    ends_at: AwareDatetime | None
    hold_expires_at: AwareDatetime | None  # set while status is "held"
    created_at: AwareDatetime
    updated_at: AwareDatetime
    conversation_id: str | None = None  # of its latest action; for the link (BRIEF-98)


class StaffAction(Contract):
    id: str
    action_type: ActionType
    status: ActionStatus
    escalation_reason: EscalationReason | None
    booking_reference: str | None
    created_at: AwareDatetime
    expires_at: AwareDatetime | None  # Citebook sets it only for "proposed" actions
    safety_patterns: list[str]  # screening pattern names of the conversation (Q-04)
    text: str | None  # action summary; untrusted
    conversation_id: str | None = None  # for the link (BRIEF-98)


class OpenSlot(Contract):
    starts_at: AwareDatetime
    ends_at: AwareDatetime


class CitebookFile(SourceFile):
    source: Literal["citebook"]
    bookings: list[Booking]
    actions: list[StaffAction]
    open_slots: list[OpenSlot]
