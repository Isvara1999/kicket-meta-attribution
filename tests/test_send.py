import json, sys
sys.path.insert(0, "src"); sys.path.insert(0, ".")
import send_to_meta
from attribution import build_events, read_sales
import main as cli


class FakeResponse:
    def __init__(self, payload): self._p = payload
    def read(self): return json.dumps(self._p).encode()


def test_send_builds_request_without_network(monkeypatch):
    captured = {}
    def fake_urlopen(req, timeout=0):
        captured["url"], captured["body"] = req.full_url, json.loads(req.data)
        return FakeResponse({"events_received": 4})
    monkeypatch.setattr(send_to_meta.urllib.request, "urlopen", fake_urlopen)
    events, _ = build_events(read_sales("data/sample_sales.csv"))
    out = send_to_meta.send(events, "123456789", "TOKEN_DE_PRUEBA", test_code="TEST1")
    assert out == {"events_received": 4}
    assert "/123456789/events" in captured["url"]
    assert captured["body"]["test_event_code"] == "TEST1"
    assert len(captured["body"]["data"]) == 4


def test_cli_is_dry_run_by_default(monkeypatch, capsys):
    monkeypatch.setattr(cli, "send_from_env", lambda e: (_ for _ in ()).throw(AssertionError("no debe enviar")))
    assert cli.main(["--archivo", "data/sample_sales.csv"]) == 0
    assert "no se envió nada" in capsys.readouterr().out
