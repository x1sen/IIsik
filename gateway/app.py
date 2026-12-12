"""Точка входа FastAPI + Strawberry GraphQL Gateway."""

from __future__ import annotations

from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request
from strawberry.fastapi import GraphQLRouter

from gateway.clients.container import ServiceClients
from gateway.clients.http import build_http_clients
from gateway.config import GatewayConfig
from gateway.schema import schema


def create_app(clients: ServiceClients | None = None) -> FastAPI:
    cfg = GatewayConfig()
    @asynccontextmanager
    async def lifespan(app):
        with httpx.Client(timeout=5.0, trust_env=False) as transport:
            app.state.clients = clients or build_http_clients(transport)
            yield

    def get_context(request: Request) -> dict:
        return {"clients": request.app.state.clients}

    graphql_app = GraphQLRouter(schema, context_getter=get_context)
    app = FastAPI(title=cfg.app_name, lifespan=lifespan)
    if clients is not None:
        app.state.clients = clients
    app.include_router(graphql_app, prefix="/graphql")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "mode": "http" if clients is None else "test"}

    return app


app = create_app()
