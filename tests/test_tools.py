import importlib
import json
from pathlib import Path
from types import SimpleNamespace

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_manifest_and_provider_reference_existing_files():
    manifest = yaml.safe_load((ROOT / "manifest.yaml").read_text())
    assert manifest["tags"] and set(manifest["tags"]) <= {"search", "business", "travel", "productivity", "utilities"}
    assert (ROOT / "_assets" / manifest["icon"]).is_file()
    assert (ROOT / manifest["privacy"]).is_file()
    assert manifest["network"]["domains"] == ["ai.opendata.best"]
    provider = yaml.safe_load((ROOT / manifest["plugins"]["tools"][0]).read_text())
    assert (ROOT / provider["extra"]["python"]["source"]).is_file()
    for tool_path in provider["tools"]:
        tool = yaml.safe_load((ROOT / tool_path).read_text())
        assert tool["identity"]["author"] == manifest["author"]
        assert (ROOT / tool["extra"]["python"]["source"]).is_file()


class FakeClient:
    def __init__(self):
        self.calls = []

    def run_extraction(self, site, endpoint, arguments, max_results=None):
        self.calls.append((site, endpoint, arguments, max_results))
        return {"jobId": "job_1", "status": "running", "done": False, "rowCount": 1, "rows": [{"title": "x"}], "nextOffset": 1}


def test_run_extraction_tool(monkeypatch):
    mod = importlib.import_module("tools.run_extraction")
    fake = FakeClient()
    monkeypatch.setattr(mod, "client_for", lambda tool: fake)
    tool = mod.RunExtractionTool(runtime=SimpleNamespace(credentials={"api_key": "odk_t"}), session=None)
    msgs = list(tool._invoke({"site": "amazon-com", "endpoint": "search", "arguments": '{"query":"grinder"}', "max_results": 3}))
    assert fake.calls == [("amazon-com", "search", {"query": "grinder"}, 3)]
    texts = [m.message.text for m in msgs if hasattr(m.message, "text")]
    assert any("Delivered 1 row(s)" in t and "offset 1" in t for t in texts)


def test_run_extraction_rejects_bad_json(monkeypatch):
    mod = importlib.import_module("tools.run_extraction")
    monkeypatch.setattr(mod, "client_for", lambda tool: (_ for _ in ()).throw(AssertionError("must not call")))
    tool = mod.RunExtractionTool(runtime=SimpleNamespace(credentials={"api_key": "odk_t"}), session=None)
    msgs = list(tool._invoke({"site": "a", "endpoint": "b", "arguments": "{oops"}))
    assert "JSON object" in msgs[0].message.text
