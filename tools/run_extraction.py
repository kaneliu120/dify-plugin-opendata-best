from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from opendata_client import OpenDataError, parse_arguments
from tools._common import client_for, emit, error_message, rows_summary


class RunExtractionTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        site = str(tool_parameters.get("site") or "").strip()
        endpoint = str(tool_parameters.get("endpoint") or "").strip()
        if not site or not endpoint:
            yield self.create_text_message("site and endpoint are required. Use search_sources and describe_source to find them.")
            return
        try:
            arguments = parse_arguments(tool_parameters.get("arguments"))
        except ValueError as exc:
            yield self.create_text_message(str(exc))
            return
        max_results = tool_parameters.get("max_results")
        try:
            max_results = int(max_results) if max_results not in (None, "") else None
        except (TypeError, ValueError):
            yield self.create_text_message("max_results must be a whole number.")
            return
        try:
            data = client_for(self).run_extraction(site, endpoint, arguments, max_results=max_results)
        except OpenDataError as exc:
            yield self.create_text_message(error_message(exc))
            return
        yield from emit(self, f"{site}/{endpoint}: {rows_summary(data)}", data)
