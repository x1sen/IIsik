"""HTTP adapters for the independent Lab 3 services."""

import json
from types import SimpleNamespace

import httpx

from gateway.clients import interfaces
from gateway.clients.container import ServiceClients
from shared.endpoints import SERVICES, service_url
from shared.exceptions import BusinessRuleError, EntityNotFoundError, ServiceError, ValidationError


class HttpServiceClient:
    def __init__(self, name: str, transport: httpx.Client):
        self._name = name
        self._url = service_url(name).rstrip("/")
        self._transport = transport
        self._methods = getattr(interfaces, f"{SERVICES[name][1]}Client").__abstractmethods__

    def __getattr__(self, method: str):
        if method not in self._methods:
            raise AttributeError(method)

        def call(*args, **kwargs):
            try:
                response = self._transport.post(
                    f"{self._url}/rpc/{method}", json={"args": args, "kwargs": kwargs}
                )
                response.raise_for_status()
            except httpx.HTTPError as exc:
                raise ServiceError(f"Service {self._name} failed to respond to {method}") from exc
            payload = json.loads(response.content, object_hook=lambda fields: SimpleNamespace(**fields))
            if hasattr(payload, "error"):
                error = payload.error
                if error.type == "EntityNotFoundError":
                    raise EntityNotFoundError(error.entity, error.entity_id)
                error_class = {
                    "BusinessRuleError": BusinessRuleError,
                    "ValidationError": ValidationError,
                }.get(error.type, ServiceError)
                raise error_class(error.message)
            return payload.result

        return call


def build_http_clients(transport: httpx.Client) -> ServiceClients:
    return ServiceClients(**{name: HttpServiceClient(name, transport) for name in SERVICES})
