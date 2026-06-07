from datetime import datetime, timezone, timedelta

import httpx
from fastapi import APIRouter, HTTPException

from app.config import settings
from app.schemas.wechat import (
    SubscribeSendIn,
    SubscribeSendOut,
    SubscriptionIn,
    SubscriptionOut,
    WechatCodeIn,
    WechatOpenidOut,
)

router = APIRouter(prefix="/wechat")

CST = timezone(timedelta(hours=8))

# 内存存储订阅记录（生产建议存 DB）
_subscriptions: dict[str, list[dict]] = {}


@router.post("/openid", response_model=WechatOpenidOut)
async def get_openid(body: WechatCodeIn):
    """微信登录换 openid"""
    url = "https://api.weixin.qq.com/sns/jscode2session"
    params = {
        "appid": settings.WECHAT_APPID,
        "secret": settings.WECHAT_SECRET,
        "js_code": body.code,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        data = resp.json()

    if "openid" not in data:
        raise HTTPException(
            status_code=400,
            detail={"error": {"code": "WECHAT_AUTH_FAILED", "message": data.get("errmsg", "unknown error")}},
        )

    return WechatOpenidOut(openid=data["openid"], sessionKeyStored=True)


@router.post("/subscriptions", response_model=SubscriptionOut)
async def save_subscription(body: SubscriptionIn):
    """保存订阅授权记录"""
    key = body.openid
    if key not in _subscriptions:
        _subscriptions[key] = []

    # 去重
    existing = [s for s in _subscriptions[key] if s["templateId"] == body.templateId]
    if existing:
        existing[0]["enabled"] = True
        existing[0]["updatedAt"] = datetime.now(CST).isoformat()
    else:
        _subscriptions[key].append({
            "openid": body.openid,
            "templateId": body.templateId,
            "scene": body.scene,
            "enabled": True,
            "updatedAt": datetime.now(CST).isoformat(),
        })

    return SubscriptionOut(
        openid=body.openid,
        templateId=body.templateId,
        enabled=True,
        updatedAt=datetime.now(CST).isoformat(),
    )


@router.post("/subscribe/send", response_model=SubscribeSendOut)
async def send_subscribe_message(body: SubscribeSendIn):
    """发送微信订阅消息（桩实现）"""
    # 生产环境调用微信 subscribeMessage.send API
    # https://developers.weixin.qq.com/miniprogram/dev/api-backend/open-api/subscribe-message/send.sendMessage.html
    return SubscribeSendOut(sent=True, msgid=f"mock_msg_{body.alertId}")
