from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from opendata_client import OpenDataClient, OpenDataError


class OpenDataBestProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            # get_account_usage is free, so checking the key never charges the balance.
            OpenDataClient(credentials.get("api_key", ""), read_timeout=30).get_account_usage()
        except OpenDataError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from exc
