from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.ws.manager import ws_manager

router = APIRouter()


@router.websocket("/ws/monitor")
async def ws_monitor(ws: WebSocket):
    """
    小程序实时监控通道。
    连接后保持长连接，后端在设备上报数据时广播设备状态更新。
    推送格式与 GET /alerts 单条记录结构一致。
    """
    await ws_manager.connect(ws)
    try:
        while True:
            # 保持连接，接收客户端心跳或命令
            data = await ws.receive_text()
            # 客户端可发 ping，服务端回 pong
            if data == "ping":
                await ws.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(ws)
