from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from opendata_client import OpenDataError
from tools._common import client_for, emit, error_message


class DescribeSourceTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        site = str(tool_parameters.get("site") or "").strip()
        if not site:
            yield self.create_text_message("site is required, for example amazon-com. Use search_sources to find it.")
            return
        try:
            data = client_for(self).describe_source(site)
        except OpenDataError as exc:
            yield self.create_text_message(error_message(exc))
            return
        yield from emit(self, f"Source {site}:", data)
