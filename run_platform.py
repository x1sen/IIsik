"""Start the twelve services and the GraphQL gateway in separate processes."""

import signal
import subprocess
import sys
import time

import httpx

from gateway.config import GatewayConfig
from shared.endpoints import SERVICES, service_url


def main():
    if hasattr(signal, "SIGBREAK"):
        signal.signal(signal.SIGBREAK, signal.default_int_handler)
    processes = []
    config = GatewayConfig()
    try:
        for name in SERVICES:
            processes.append(subprocess.Popen([sys.executable, "-m", "services.runtime", name]))
        deadline = time.monotonic() + 45
        pending = set(SERVICES)
        with httpx.Client(timeout=0.5, trust_env=False) as transport:
            while pending:
                if any(process.poll() is not None for process in processes):
                    raise RuntimeError("An internal service exited during startup")
                if time.monotonic() >= deadline:
                    raise RuntimeError(f"Services failed to start: {', '.join(sorted(pending))}")
                for name in tuple(pending):
                    try:
                        response = transport.get(f"{service_url(name).rstrip('/')}/health")
                        if response.is_success and response.json().get("service") == name:
                            pending.remove(name)
                    except httpx.RequestError:
                        continue
                if pending:
                    time.sleep(0.2)
        processes.append(subprocess.Popen([
            sys.executable, "-m", "uvicorn", "gateway.app:app",
            "--host", config.host, "--port", str(config.port),
        ]))
        while all(process.poll() is None for process in processes):
            time.sleep(0.3)
        raise RuntimeError("A platform process exited")
    except KeyboardInterrupt:
        pass
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
        for process in processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    main()
