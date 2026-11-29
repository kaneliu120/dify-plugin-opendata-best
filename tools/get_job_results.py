from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from opendata_client import OpenDataError
from tools._common import client_for, emit, error_message, rows_summary


class GetJobResultsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        job_id = str(tool_parameters.get("job_id") or "").strip()
        if not job_id:
            yield self.create_text_message("job_id is required.")
            return
        try:
            offset = int(tool_parameters.get("offset") or 0)
        except (TypeError, ValueError):
            yield self.create_text_message("offset must be a whole number.")
            return
        try:
            data = client_for(self).get_job_results(job_id, offset)
        except OpenDataError as exc:
            yield self.create_text_message(error_message(exc))
            return
        yield from emit(self, rows_summary(data), data)
