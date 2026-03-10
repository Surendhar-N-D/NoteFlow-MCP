import os
from typing import Any

import httpx
from dotenv import load_dotenv
from fastmcp import FastMCP


load_dotenv()


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


API_KEY = os.getenv("NOTES_API_KEY", "").strip()
BASE_URL = _require_env("NOTES_API_URL").rstrip("/")

mcp = FastMCP("noteflow-mcp")

HEADERS = {"Content-Type": "application/json"}
if API_KEY:
    HEADERS["Authorization"] = f"Bearer {API_KEY}"


async def _request(method: str, path: str, **kwargs: Any) -> Any:
    timeout = httpx.Timeout(20.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.request(
            method,
            f"{BASE_URL}{path}",
            headers=HEADERS,
            **kwargs,
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def create_note(title: str, content: str) -> Any:
    return await _request(
        "POST",
        "/posts/add",
        json={"title": title, "body": content},
    )


@mcp.tool()
async def list_notes() -> Any:
    return await _request("GET", "/posts")


def main() -> None:
    mcp.run(transport='streamable-http',port=8090,host='0.0.0.0')


if __name__ == "__main__":
    main()
