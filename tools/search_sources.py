from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from opendata_client import OpenDataError
from tools._common import client_for, emit, error_message


class SearchSourcesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = str(tool_parameters.get("query") or "").strip()
        category = str(tool_parameters.get("category") or "").strip() or None
        limit = tool_parameters.get("limit") or 10
        try:
            data = client_for(self).search_sources(query, category=category, limit=int(limit))
        except OpenDataError as exc:
            yield self.create_text_message(error_message(exc))
            return
        count = data.get("count") if isinstance(data, dict) else None
        yield from emit(self, f"Found {count} matching source(s).", data)
