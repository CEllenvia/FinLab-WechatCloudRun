from pydantic import BaseModel


class DeviceOut(BaseModel):
    id: str
    name: str
    area: str
    online: bool
    temp: float | None = None
    humidity: float | None = None
    signal: int | None = None
    updatedAt: str | None = None


class DeviceDataIn(BaseModel):
    """电脑上位机上报数据"""
    temp: float
    humidity: float
    signal: int = 0
