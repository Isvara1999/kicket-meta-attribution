"""Envía los eventos a Meta. Las credenciales llegan SOLO por variables de entorno."""
import json, os, urllib.request

def send(events: list[dict], dataset_id: str, token: str, test_code: str | None = None) -> dict:
    body = {"data": events}
    if test_code:
        body["test_event_code"] = test_code  # modo prueba: no cuenta para anuncios
    req = urllib.request.Request(
        f"https://graph.facebook.com/v21.0/{dataset_id}/events?access_token={token}",
        json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())

def send_from_env(events):
    return send(events, os.environ["META_DATASET_ID"], os.environ["META_TOKEN"],
                os.environ.get("META_TEST_CODE"))
