"""Demo sin red ni claves: lee ventas de ejemplo y muestra qué se enviaría a Meta."""
import json, sys
sys.path.insert(0, "src")
from attribution import read_sales, build_events

sales = read_sales("data/sample_sales.csv")
events, omitted = build_events(sales)
print(f"Ventas: {len(sales)} | eventos a enviar: {len(events)} | omitidas: {omitted}")
print("Primer evento (datos personales ya hasheados):")
print(json.dumps(events[0], indent=2))
