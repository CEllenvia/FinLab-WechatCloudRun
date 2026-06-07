from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.alert import Alert
from app.schemas.alert import (
    AlertAckIn,
    AlertEscalateIn,
    AlertEscalateOut,
    AlertOut,
)

router = APIRouter()

CST = timezone(timedelta(hours=8))


def _alert_to_out(a: Alert) -> AlertOut:
    return AlertOut(
        id=a.id,
        level=a.level,
        title=a.title,
        device=a.device_id,
        area=a.area,
        value=a.value,
        threshold=a.threshold,
        time=a.created_at.strftime("%H:%M:%S") if a.created_at else "",
        handled=a.handled,
        ackedAt=a.acked_at.isoformat() if a.acked_at else None,
        ackedBy=a.acked_by,
    )


@router.get("/alerts", response_model=list[AlertOut])
async def get_alerts(
    handled: bool | None = Query(None),
    limit: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """获取告警列表"""
    stmt = select(Alert).order_by(Alert.created_at.desc())
    if handled is not None:
        stmt = stmt.where(Alert.handled == handled)
    stmt = stmt.limit(limit)

    result = await db.execute(stmt)
    alerts = result.scalars().all()
    return [_alert_to_out(a) for a in alerts]


@router.post("/alerts/{alert_id}/ack", response_model=AlertOut)
async def ack_alert(
    alert_id: str,
    body: AlertAckIn = AlertAckIn(),
    db: AsyncSession = Depends(get_db),
):
    """确认告警"""
    alert = await db.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail={"error": {"code": "ALERT_NOT_FOUND", "message": "alert not found"}})

    alert.handled = True
    alert.acked_at = datetime.now(CST)
    alert.acked_by = body.operator
    alert.level = "info"
    await db.commit()
    await db.refresh(alert)
    return _alert_to_out(alert)


@router.post("/alerts/{alert_id}/escalate", response_model=AlertEscalateOut)
async def escalate_alert(
    alert_id: str,
    body: AlertEscalateIn = AlertEscalateIn(),
    db: AsyncSession = Depends(get_db),
):
    """触发 CALL 兜底"""
    alert = await db.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail={"error": {"code": "ALERT_NOT_FOUND", "message": "alert not found"}})

    alert.escalated = True
    alert.escalated_channel = body.channel
    alert.escalated_at = datetime.now(CST)
    await db.commit()

    return AlertEscalateOut(
        id=alert.id,
        escalated=True,
        channel=body.channel,
        status="queued",
        queuedAt=alert.escalated_at.isoformat(),
    )
