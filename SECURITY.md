# Security Policy

## Alcance

Esta es una aplicación de escritorio local. No incluye autenticación, servidor web, base de datos ni claves API privadas.

## Datos locales

La aplicación puede generar estos archivos al ejecutarse:

- `data/history.json`: historial local de las últimas conversiones.
- `data/rates_cache.json`: caché local de tasas de cambio.

Estos archivos están excluidos en `.gitignore` porque son datos de uso local y no deben publicarse en GitHub.

## Red

La única conexión externa esperada es la consulta HTTPS a:

```text
https://open.er-api.com/v6/latest/PEN
```

Se usa para actualizar tasas de moneda con base en PEN. Si falla, la aplicación usa caché local o tasas internas de respaldo.

## Medidas aplicadas

- No se guardan contraseñas, tokens ni claves API.
- La URL de tasas es fija y usa HTTPS.
- Las respuestas externas se validan antes de usarse.
- La app rechaza tasas faltantes, no numéricas, infinitas, cero o negativas.
- La caché solo se acepta si declara base `PEN`.
- El historial limita longitud de campos y elimina saltos de línea.
- Los JSON locales se escriben de forma atómica para reducir archivos corruptos.
- `__pycache__`, builds, entornos virtuales y datos generados están excluidos del repositorio.

## Antes de publicar

Revisa que estos archivos no se agreguen al commit:

```text
data/history.json
data/rates_cache.json
__pycache__/
.venv/
build/
dist/
```

Si inicializas Git, puedes comprobarlo con:

```powershell
git status --ignored
```

