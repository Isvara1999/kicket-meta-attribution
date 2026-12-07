# Kicket → Meta: atribución de ventas por anuncio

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
- **Valor real:** se envía `total − reembolsos`; las ventas totalmente reembolsadas se omiten.
- **Ventas sin contacto:** se omiten, porque Meta no puede asociarlas a una persona.
- **Secretos:** solo por variables de entorno / GitHub Secrets. El código no contiene claves ni IDs reales.
- **Modo prueba:** `META_TEST_CODE` envía eventos de test que no afectan la optimización.

## Probarlo (sin red ni claves)

```bash
python3 demo.py
python3 -m pytest tests/
```

## Límites conocidos

- Meta solo acepta eventos de los últimos 7 días por este camino, y no atribuye ventas anteriores a la creación del conjunto de datos.
- Solo atribuye si el mail o teléfono coincide con una cuenta que interactuó con el anuncio (ventana: 1 día visto / 7 días clic). El total por anuncio es menor que las ventas totales.
- Un anuncio con pocas ventas da cifras ruidosas; conviene esperar varios días.

## Seguridad

No subas nunca claves, tokens ni CSV con clientes reales. `.gitignore` excluye `.env` y todo `data/` salvo el archivo de ejemplo.

Licencia: MIT.
