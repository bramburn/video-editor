from __future__ import annotations

import uuid
from typing import Callable

from starlette.types import ASGIApp, Receive, Scope, Send


class CorrelationIdMiddleware:
    def __init__(self, app: ASGIApp, header_name: str = "X-Request-ID") -> None:
        self.app = app
        self.header_name = header_name

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_wrapper(message):
            if message.get("type") == "http.response.start":
                headers = message.setdefault("headers", [])
                # Extract from incoming headers if present; else generate
                req_headers = dict(scope.get("headers") or [])
                cid = req_headers.get(self.header_name.lower().encode())
                if cid is None:
                    cid = str(uuid.uuid4()).encode()
                headers.append((self.header_name.encode(), cid))
            await send(message)

        await self.app(scope, receive, send_wrapper)

