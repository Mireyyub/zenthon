"""
WebSocket server — Phase 4 typed events.

Preferred path: mount on main FastAPI app via register_websocket(app).
Standalone create_ws_app() kept for optional separate process.
"""

import asyncio
from typing import Any

from core.logger import logger


def register_websocket(app: Any) -> None:
    """Attach /ws to an existing FastAPI application."""
    try:
        from fastapi import WebSocket, WebSocketDisconnect
    except ImportError:
        logger.warning("[websocket] fastapi not available — skip /ws")
        return

    from interfaces.websocket.hub import ws_hub

    @app.websocket("/ws")
    async def ws_endpoint(websocket: WebSocket) -> None:
        # The desktop server may run with ASGI lifespan disabled.
        ws_hub.set_loop(asyncio.get_running_loop())
        ws_hub.attach_event_bus()
        try:
            await ws_hub.connect(websocket)
            while True:
                data = await websocket.receive_text()
                await ws_hub.handle_client_message(websocket, data)
        except WebSocketDisconnect:
            pass
        except Exception as e:
            logger.error(f"[websocket] error: {e}")
        finally:
            ws_hub.disconnect(websocket)

    logger.info("[websocket] /ws registered on main app")


def create_ws_app():
    """Standalone FastAPI app with only /ws (legacy helper)."""
    try:
        from fastapi import FastAPI
    except ImportError:
        logger.warning("[websocket] fastapi not available")
        return None

    app = FastAPI(title="Leon WebSocket", version="0.7.0")
    register_websocket(app)
    return app
