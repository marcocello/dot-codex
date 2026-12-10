from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, StringConstraints


class EchoMessage(BaseModel):
    message: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


app = FastAPI(title="Standalone API")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/ready")
def readiness() -> dict[str, str]:
    return {"status": "ready"}


@app.post("/api/echo")
def echo(body: EchoMessage) -> EchoMessage:
    return body
