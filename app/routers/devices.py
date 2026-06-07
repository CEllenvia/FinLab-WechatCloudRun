from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.device import Device
from app.models.sensor_record import SensorRecord
from app.schemas.device import DeviceDataIn, DeviceOut
from app.ws.manager import ws_manager

router = APIRouter()


@router.get("/devices", response_model=list[DeviceOut])
async def get_devices(db: AsyncSession = Depends(get_db)):
    """获取设备列表，包含最新传感器数据"""
    # 子查询：每个设备最新一条 sensor_record
    latest_subq = (
        select(
            SensorRecord.device_id,
            func.max(SensorRecord.id).label("max_id"),
        )
        .group_by(SensorRecord.device_id)
        .subquery()
    )

    stmt = (
        select(Device, SensorRecord)
        .outerjoin(latest_subq, Device.id == latest_subq.c.device_id)
        .outerjoin(SensorRecord, SensorRecord.id == latest_subq.c.max_id)
    )
    result = await db.execute(stmt)
    rows = result.all()

    devices = []
    for device, record in rows:
        d = DeviceOut(
            id=device.id,
            name=device.name,
            area=device.area,
            online=device.online,
            temp=record.temp if record else None,
            humidity=record.humidity if record else None,
            signal=record.signal_strength if record else None,
            updatedAt=record.recorded_at.strftime("%H:%M:%S") if record else None,
        )
        devices.append(d)
    return devices


@router.post("/devices/{device_id}/data")
async def upload_device_data(
    device_id: str,
    body: DeviceDataIn,
    db: AsyncSession = Depends(get_db),
):
    """电脑上位机上报传感器数据"""
    device = await db.get(Device, device_id)
    if not device:
        # 自动注册设备
        device = Device(
            id=device_id,
            name=device_id,
            area="unknown",
            online=True,
            last_seen=datetime.utcnow(),
        )
        db.add(device)
    else:
        device.online = True
        device.last_seen = datetime.utcnow()

    record = SensorRecord(
        device_id=device_id,
        temp=body.temp,
        humidity=body.humidity,
        signal_strength=body.signal,
        recorded_at=datetime.utcnow(),
    )
    db.add(record)
    await db.commit()

    # 通过 WebSocket 广播最新设备状态
    await ws_manager.broadcast({
        "type": "device_update",
        "data": {
            "id": device.id,
            "name": device.name,
            "area": device.area,
            "online": device.online,
            "temp": body.temp,
            "humidity": body.humidity,
            "signal": body.signal,
            "updatedAt": record.recorded_at.strftime("%H:%M:%S"),
        },
    })

    return {"ok": True}
