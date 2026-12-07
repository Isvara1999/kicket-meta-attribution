"""Convierte ventas en eventos 'Purchase' para la API de Conversiones de Meta.
Los datos personales se normalizan y se hashean con SHA-256; nunca salen en claro."""
import csv, hashlib, re
from datetime import datetime

def sha256(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()

def phone_hashes(phone: str) -> list[str]:
    """Argentina: el celular puede estar con o sin el 9 (+549...). Se prueban ambas variantes."""
    d = re.sub(r"\D", "", phone or "")
    if not d:
        return []
    if d.startswith("549") and len(d) == 13:
        return [sha256(d), sha256("54" + d[3:])]
    return [sha256(d)]

def sale_to_event(sale: dict) -> dict | None:
    """Devuelve el evento de Meta, o None si la venta no sirve (sin contacto o sin valor)."""
    value = round(float(sale["total"] or 0) - float(sale.get("refunded") or 0), 2)
    if value <= 0:
        return None
    user = {"country": [sha256("ar")]}
    email = (sale.get("email") or "").strip().lower()
    if email:
        user["em"] = [sha256(email)]
    phones = phone_hashes(sale.get("phone"))
    if phones:
        user["ph"] = phones
    if "em" not in user and "ph" not in user:
        return None  # sin mail ni teléfono Meta no puede asociar la venta a una persona
    return {
        "event_name": "Purchase",
        "event_id": f"sale-{sale['sale_id']}",  # evita duplicados si se reenvía
        "event_time": int(datetime.fromisoformat(sale["closed_at"]).timestamp()),
        "action_source": "other",
        "user_data": user,
        "custom_data": {"value": value, "currency": sale.get("currency") or "ARS"},
    }

def read_sales(path: str) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def build_events(sales: list[dict]) -> tuple[list[dict], int]:
    events = [e for s in sales if (e := sale_to_event(s))]
    return events, len(sales) - len(events)
