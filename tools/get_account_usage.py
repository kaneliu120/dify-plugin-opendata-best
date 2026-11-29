from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from opendata_client import OpenDataError
from tools._common import client_for, emit, error_message


class GetAccountUsageTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            data = client_for(self).get_account_usage()
        except OpenDataError as exc:
            yield self.create_text_message(error_message(exc))
            return
        yield from emit(self, "Account usage:", data)
