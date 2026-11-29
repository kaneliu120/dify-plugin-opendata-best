import json
from collections.abc import Generator
from typing import Any

from dify_plugin.entities.tool import ToolInvokeMessage

from opendata_client import OpenDataClient, OpenDataError

# Keeps the text handed to an LLM bounded; the full result stays in the JSON message.
MAX_TEXT_CHARS = 30000


def client_for(tool: Any) -> OpenDataClient:
    return OpenDataClient(tool.runtime.credentials.get("api_key", ""))


def to_text(summary: str, data: Any) -> str:
    body = json.dumps(data, ensure_ascii=False)
    if len(body) > MAX_TEXT_CHARS:
        body = body[:MAX_TEXT_CHARS] + " ... (truncated; the full result is in the JSON output)"
    return f"{summary}\n{body}" if summary else body


def emit(tool: Any, summary: str, data: Any) -> Generator[ToolInvokeMessage, None, None]:
    yield tool.create_json_message(data if isinstance(data, dict) else {"result": data})
    yield tool.create_text_message(to_text(summary, data))


def error_message(exc: OpenDataError) -> str:
    parts = [str(exc)]
    if exc.code:
        parts.append(f"(code: {exc.code})")
    if not exc.charged:
        parts.append("Nothing was charged.")
    return " ".join(parts)


def rows_summary(data: Any) -> str:
    if not isinstance(data, dict):
        return ""
    rows = data.get("rows")
    count = len(rows) if isinstance(rows, list) else data.get("rowCount")
    parts = [f"Delivered {count} row(s)"]
    if data.get("jobId"):
        parts.append(f"job {data['jobId']}")
    if data.get("status"):
        parts.append(f"status {data['status']}")
    if data.get("done") is False:
        nxt = data.get("nextOffset")
        parts.append(f"more rows may follow; call get_job_results with offset {nxt}" if nxt is not None else "more rows may follow")
    return ", ".join(parts) + "."
