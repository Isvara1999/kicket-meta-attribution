# Kicket → Meta: atribución de ventas por anuncio

> **English summary.** Pipeline that sends closed sales from an order system to the Meta Conversions API so Meta can attribute purchases to the ad each customer saw or clicked. Personal data is SHA-256 hashed, events are idempotent (`event_id` = sale id), and secrets only come from environment variables. This repo is a demo with fictional data; the original runs daily for a real restaurant. Not affiliated with Kicket or Meta.

Pipeline que toma las ventas cerradas de un sistema de pedidos (en el caso real, [Kicket](https://kicket.club)) y las envía a la **API de Conversiones de Meta**, para que Meta las atribuya al anuncio que vio o tocó cada cliente. Así Ads Manager muestra compras y ROAS **por anuncio**, no solo conversaciones iniciadas.

Nació para un negocio gastronómico real (smash burgers, Córdoba, Argentina) cuyos pedidos llegan por Instagram/WhatsApp, donde el anuncio de origen no queda registrado. Este repositorio es una **versión de demostración con datos inventados**.

## Cómo funciona

```mermaid
flowchart LR
    A[Sistema de pedidos<br/>ventas cerradas] --> B[Normalizar<br/>mail y teléfono]
    B --> C[Hash SHA-256<br/>datos personales]
    C --> D[Evento Purchase<br/>valor − reembolsos]
    D --> E[API de Conversiones<br/>de Meta]
    E --> F[Meta cruza con quién<br/>vio o tocó cada anuncio]
    F --> G[Compras y ROAS<br/>por anuncio en Ads Manager]
```

Ejecución diaria con GitHub Actions (ver `.github/workflows/ventas-a-meta.example.yml`).

## Decisiones de diseño

- **Privacidad:** mail, teléfono y nombre se normalizan y hashean con SHA-256 antes de salir. Nada personal viaja en claro.
- **Idempotencia:** cada evento lleva `event_id` = id de venta. Si una ventana se solapa o se reenvía, Meta descarta el duplicado.
- **Teléfonos argentinos:** el celular puede venir con o sin el `9` (`+549…` / `+54…`); se envían ambas variantes para mejorar la coincidencia.
- **Por qué dos variantes de teléfono:** Meta compara contra el número que la persona cargó en su cuenta, que puede incluir o no el `9` móvil argentino. Enviar las dos sube la chance de coincidencia sin inventar datos.
- **Valor real:** se envía `total − reembolsos`; las ventas totalmente reembolsadas se omiten.
- **Ventas sin contacto:** se omiten, porque Meta no puede asociarlas a una persona.
- **Secretos:** solo por variables de entorno / GitHub Secrets. El código no contiene claves ni IDs reales.
- **Modo prueba:** `META_TEST_CODE` envía eventos de test que no afectan la optimización.

## Probarlo (sin red ni claves)

Requiere **Python 3.10 o más**.

```bash
pip install -r requirements-dev.txt
python3 demo.py                 # muestra un evento ya hasheado
python3 main.py                 # simula el envío con las ventas de ejemplo
python3 -m pytest tests/        # 6 pruebas, sin red
```

Para enviar de verdad (con tus propios datos): definí `META_DATASET_ID` y `META_TOKEN` como variables de entorno y ejecutá `python3 main.py --archivo tus_ventas.csv --enviar`. Con `META_TEST_CODE` los eventos se marcan como prueba.

## Resultado en producción

Primer envío real del pipeline original: Meta aceptó 18 de las 19 ventas del período; la restante no tenía mail ni teléfono. *(Dato aportado por el autor; el repositorio original es privado y no se puede comprobar desde acá.)* Todavía no hay resultados por anuncio: la atribución necesita varios días de datos.

## Límites conocidos

- Meta solo acepta eventos de los últimos 7 días por este camino, y no atribuye ventas anteriores a la creación del conjunto de datos.
- Solo atribuye si el mail o teléfono coincide con una cuenta que interactuó con el anuncio (ventana: 1 día visto / 7 días clic). El total por anuncio es menor que las ventas totales.
- Un anuncio con pocas ventas da cifras ruidosas; conviene esperar varios días.

## Seguridad

No subas nunca claves, tokens ni CSV con clientes reales. `.gitignore` excluye `.env` y todo `data/` salvo el archivo de ejemplo.

Este proyecto no está afiliado a Kicket ni a Meta. Licencia: MIT.
