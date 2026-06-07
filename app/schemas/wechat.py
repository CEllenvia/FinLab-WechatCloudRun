from pydantic import BaseModel


class WechatCodeIn(BaseModel):
    code: str


class WechatOpenidOut(BaseModel):
    openid: str
    sessionKeyStored: bool


class SubscriptionIn(BaseModel):
    openid: str
    templateId: str
    scene: str = "device_alert"


class SubscriptionOut(BaseModel):
    openid: str
    templateId: str
    enabled: bool
    updatedAt: str


class SubscribeSendIn(BaseModel):
    openid: str
    templateId: str
    alertId: str


class SubscribeSendOut(BaseModel):
    sent: bool
    msgid: str
