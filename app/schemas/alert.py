from datetime import datetime

from pydantic import BaseModel


class AlertOut(BaseModel):
    id: str
    level: str
    title: str
    device: str
    area: str
    value: str
    threshold: str
    time: str
    handled: bool
    ackedAt: str | None = None
    ackedBy: str | None = None


class AlertAckIn(BaseModel):
    operator: str = "Visitor"


class AlertEscalateIn(BaseModel):
    channel: str = "phone"
    operator: str = "Visitor"


class AlertEscalateOut(BaseModel):
    id: str
    escalated: bool
    channel: str
    status: str
    queuedAt: str
