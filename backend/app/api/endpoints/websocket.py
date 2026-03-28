"""WebSocket endpoint for real-time monitoring."""

from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(tags=["WebSocket"])


class ConnectionManager:
    """Manages active WebSocket connections for real-time monitoring."""

    def __init__(self) -> None:
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict[str, Any]) -> None:
        """Send a message to all connected clients."""
        disconnected: list[WebSocket] = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)

        for conn in disconnected:
            self.disconnect(conn)

    @property
    def connection_count(self) -> int:
        return len(self.active_connections)


manager = ConnectionManager()


@router.websocket("/ws/monitor")
async def monitor_websocket(websocket: WebSocket) -> None:
    """Real-time monitoring WebSocket endpoint.

    Clients connect to receive live threat feed updates including:
    - New scan results
    - Alert notifications
    - System health metrics

    Send JSON messages to filter the feed:
    {"filter": {"severity": ["high", "critical"]}}
    """
    await manager.connect(websocket)
    try:
        # Send initial connection confirmation
        await websocket.send_json(
            {
                "type": "connection_established",
                "timestamp": datetime.now(UTC).isoformat(),
                "active_connections": manager.connection_count,
            }
        )

        while True:
            # Listen for client messages (filter updates, pings)
            try:
                data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                message = json.loads(data)

                if message.get("type") == "ping":
                    await websocket.send_json(
                        {
                            "type": "pong",
                            "timestamp": datetime.now(UTC).isoformat(),
                        }
                    )
                elif message.get("type") == "filter":
                    await websocket.send_json(
                        {
                            "type": "filter_updated",
                            "filter": message.get("filter", {}),
                            "timestamp": datetime.now(UTC).isoformat(),
                        }
                    )
            except asyncio.TimeoutError:
                # Send heartbeat
                await websocket.send_json(
                    {
                        "type": "heartbeat",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "active_connections": manager.connection_count,
                    }
                )

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)


async def broadcast_scan_result(scan_result: dict[str, Any]) -> None:
    """Broadcast a scan result to all connected WebSocket clients."""
    await manager.broadcast(
        {
            "type": "scan_result",
            "data": scan_result,
            "timestamp": datetime.now(UTC).isoformat(),
        }
    )


async def broadcast_alert(alert_data: dict[str, Any]) -> None:
    """Broadcast a new alert to all connected WebSocket clients."""
    await manager.broadcast(
        {
            "type": "new_alert",
            "data": alert_data,
            "timestamp": datetime.now(UTC).isoformat(),
        }
    )
