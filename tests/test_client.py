import json
import os

import pytest
import requests

import opendata_client as oc
from opendata_client import OpenDataClient, OpenDataError, parse_arguments


class FakeResponse:
    def __init__(self, status=200, body=None, ctype="application/json", text=None):
        self.status_code = status
        self.headers = {"content-type": ctype}
        self._body = body
        self.text = text if text is not None else json.dumps(body)

    def json(self):
        if self._body is None:
            raise ValueError("no json")
        return self._body


class FakeSession:
    def __init__(self, response=None, exc=None):
        self.response = response
        self.exc = exc
        self.calls = []

    def post(self, url, json=None, headers=None, timeout=None, allow_redirects=None):
        self.calls.append({"url": url, "json": json, "headers": headers, "timeout": timeout})
        if self.exc:
            raise self.exc
        return self.response


def ok(structured):
    return {"jsonrpc": "2.0", "id": "x", "result": {"content": [{"type": "text", "text": json.dumps(structured)}], "structuredContent": structured, "isError": False}}


def test_requires_key():
    with pytest.raises(OpenDataError) as e:
        OpenDataClient("  ")
    assert e.value.code == "authentication_required"


def test_run_extraction_request_shape_and_result():
    data = {"jobId": "job_1", "status": "succeeded", "done": True, "rowCount": 2, "rows": [{"a": 1}, {"a": 2}]}
    s = FakeSession(FakeResponse(body=ok(data)))
    c = OpenDataClient("odk_test", session=s)
    out = c.run_extraction("amazon-com", "search", {"query": "x"}, max_results=2)
    assert out == data
    call = s.calls[0]
    assert call["url"] == "https://ai.opendata.best/mcp"
    assert call["headers"]["Authorization"] == "Bearer odk_test"
    assert "text/event-stream" in call["headers"]["Accept"]
    assert call["json"]["method"] == "tools/call"
    assert call["json"]["params"] == {"name": "run_extraction", "arguments": {"site": "amazon-com", "endpoint": "search", "arguments": {"query": "x"}, "maxResults": 2}}


def test_sse_response_is_parsed():
    data = {"matches": [], "count": 0}
    text = "event: message\ndata: " + json.dumps(ok(data)) + "\n\n"
    s = FakeSession(FakeResponse(ctype="text/event-stream", text=text))
    assert OpenDataClient("odk_t", session=s).search_sources("") == data


def test_content_text_fallback():
    body = {"jsonrpc": "2.0", "id": 1, "result": {"content": [{"type": "text", "text": "{\"count\": 3}"}], "isError": False}}
    s = FakeSession(FakeResponse(body=body))
    assert OpenDataClient("odk_t", session=s).search_sources("maps") == {"count": 3}


def test_tool_error_is_raised_with_code_and_not_charged():
    err = {"error": {"code": "no_results", "message": "No results matched this query. Nothing was charged.", "retryable": False, "charged": False}, "jobId": "j"}
    body = {"jsonrpc": "2.0", "id": 1, "result": {"content": [{"type": "text", "text": json.dumps(err)}], "structuredContent": err, "isError": True}}
    s = FakeSession(FakeResponse(body=body))
    with pytest.raises(OpenDataError) as e:
        OpenDataClient("odk_t", session=s).run_extraction("a", "b", {})
    assert e.value.code == "no_results"
    assert e.value.charged is False


@pytest.mark.parametrize("status,code", [(401, "authentication_required"), (403, "authentication_required"), (429, "rate_limited"), (502, "http_error")])
def test_http_errors(status, code):
    s = FakeSession(FakeResponse(status=status, body={}))
    with pytest.raises(OpenDataError) as e:
        OpenDataClient("odk_secret_value", session=s).get_account_usage()
    assert e.value.code == code
    assert "odk_secret_value" not in str(e.value)


def test_rpc_error():
    s = FakeSession(FakeResponse(body={"jsonrpc": "2.0", "id": 1, "error": {"code": -32602, "message": "unknown tool"}}))
    with pytest.raises(OpenDataError) as e:
        OpenDataClient("odk_t", session=s).describe_source("nope")
    assert "unknown tool" in str(e.value)


def test_timeout_maps_to_retryable():
    s = FakeSession(exc=requests.Timeout())
    with pytest.raises(OpenDataError) as e:
        OpenDataClient("odk_t", session=s).get_account_usage()
    assert e.value.code == "timeout" and e.value.retryable


def test_search_limit_is_clamped():
    s = FakeSession(FakeResponse(body=ok({"matches": [], "count": 0})))
    OpenDataClient("odk_t", session=s).search_sources("jobs", category="Jobs", limit=500)
    assert s.calls[0]["json"]["params"]["arguments"] == {"query": "jobs", "category": "Jobs", "limit": 50}


def test_parse_arguments():
    assert parse_arguments('{"query": "x"}') == {"query": "x"}
    assert parse_arguments({"a": 1}) == {"a": 1}
    assert parse_arguments("") == {}
    with pytest.raises(ValueError):
        parse_arguments("[1,2]")
    with pytest.raises(ValueError):
        parse_arguments("not json")


@pytest.mark.skipif(not os.environ.get("OPENDATA_LIVE"), reason="set OPENDATA_LIVE=1 to call the real service")
def test_live_invalid_key_is_rejected():
    with pytest.raises(OpenDataError) as e:
        OpenDataClient("odk_invalid_live_test_key", read_timeout=30).get_account_usage()
    assert e.value.code == "authentication_required"


@pytest.mark.skipif(not os.environ.get("OPENDATA_LIVE"), reason="set OPENDATA_LIVE=1 to call the real service")
def test_live_public_catalog(monkeypatch):
    # The keyless discovery endpoint exposes the same catalog tools as /mcp.
    monkeypatch.setattr(oc, "MCP_PATH", "/public/mcp")
    session = requests.Session()
    real_post = session.post

    def anonymous_post(url, headers=None, **kw):
        headers = {k: v for k, v in (headers or {}).items() if k != "Authorization"}
        return real_post(url, headers=headers, **kw)

    session.post = anonymous_post
    c = OpenDataClient("odk_unused", read_timeout=30, session=session)
    data = c.search_sources("amazon")
    assert data["count"] >= 1
    assert data["matches"][0]["site"] == "amazon-com"
