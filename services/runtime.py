"""Run one internal service and its SQLite database per process."""

from contextlib import asynccontextmanager
from importlib import import_module
from inspect import signature
import argparse

from fastapi import FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel

from gateway.clients import interfaces
from gateway.clients.mocks import make_local_client
from shared.db import connect_sqlite
from shared.endpoints import SERVICES, service_port
from shared.exceptions import EntityNotFoundError, ServiceError


def open_service(name: str):
    _, cls, seed_name = SERVICES[name]
    package = f"services.{name}_service"
    config = getattr(import_module(f"{package}.config"), f"{cls}ServiceConfig")
    repository = getattr(import_module(f"{package}.repository"), f"{cls}Repository")
    service = getattr(import_module(f"{package}.service"), f"{cls}Service")
    seed = getattr(import_module(f"{package}.seed"), seed_name)
    conn = connect_sqlite(config().db_path)
    try:
        repo = repository(conn)
        seed(conn)
        return conn, service(repo)
    except Exception:
        conn.close()
        raise


class Call(BaseModel):
    args: list
    kwargs: dict


def create_app(name: str) -> FastAPI:
    interface = getattr(interfaces, f"{SERVICES[name][1]}Client")
    allowed = interface.__abstractmethods__

    @asynccontextmanager
    async def lifespan(app):
        conn, service = open_service(name)
        try:
            app.state.client = make_local_client(name, service)
            yield
        finally:
            conn.close()

    app = FastAPI(title=f"PDP {name}", lifespan=lifespan)

    @app.get("/health")
    async def health():
        return {"status": "ok", "service": name}

    @app.post("/rpc/{method}")
    async def invoke(method: str, call: Call):
        if method not in allowed:
            raise HTTPException(404, "Unknown service operation")
        operation = getattr(app.state.client, method)
        try:
            bound = signature(operation).bind(*call.args, **call.kwargs)
        except TypeError as exc:
            raise HTTPException(422, str(exc)) from exc
        try:
            return {"result": jsonable_encoder(operation(*bound.args, **bound.kwargs))}
        except ServiceError as exc:
            error = {"type": type(exc).__name__, "message": str(exc)}
            if isinstance(exc, EntityNotFoundError):
                error.update(entity=exc.entity, entity_id=exc.entity_id)
            return {"error": error}

    return app


if __name__ == "__main__":
    import uvicorn

    parser = argparse.ArgumentParser()
    parser.add_argument("service", choices=SERVICES)
    args = parser.parse_args()
    uvicorn.run(create_app(args.service), host="127.0.0.1", port=service_port(args.service))
