"""Lee ventas de un CSV y las envía (o simula el envío) a la API de Conversiones de Meta.

Por defecto NO envía nada: muestra el resumen. Para enviar de verdad hay que pasar --enviar
y definir META_DATASET_ID y META_TOKEN como variables de entorno (nunca en el código).
"""
import argparse, sys
sys.path.insert(0, "src")
from attribution import read_sales, build_events
from send_to_meta import send_from_env


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archivo", default="data/sample_sales.csv", help="CSV de ventas")
    ap.add_argument("--enviar", action="store_true", help="envía a Meta (por defecto solo simula)")
    a = ap.parse_args(argv)
    sales = read_sales(a.archivo)
    events, omitted = build_events(sales)
    print(f"Ventas: {len(sales)} | eventos: {len(events)} | omitidas: {omitted}")
    if not a.enviar:
        print("Simulación (--dry-run implícito): no se envió nada.")
        return 0
    if not events:
        print("No hay eventos para enviar.")
        return 0
    print("Respuesta de Meta:", send_from_env(events))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
