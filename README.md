# DALI Unit Converter

Conversor de unidades de escritorio hecho con Python 3.11+ y CustomTkinter. La aplicación usa una arquitectura orientada a objetos con separación MVC: la lógica de conversión vive fuera de la interfaz, los servicios gestionan persistencia/API y la vista solo renderiza estado y eventos.

## Características

- Tema oscuro por defecto con estética AI/tech.
- Toggle claro/oscuro desde la barra lateral.
- Sidebar de categorías y panel derecho de conversión.
- Conversión en tiempo real mientras escribes.
- Selectores de unidad origen/destino con búsqueda rápida.
- Botón de intercambio con microanimación visual.
- Historial persistente de las últimas 10 conversiones en `data/history.json`.
- Monedas con base PEN usando API REST y caché local en `data/rates_cache.json`.
- Fallback de tasas si la API no está disponible.
- Copia de resultado al portapapeles.
- Manejo de errores para entradas inválidas, API caída y overflow.
- Atajos: `Ctrl+L` entrada, `Ctrl+F` búsqueda, `Ctrl+S` swap, `Ctrl+C` copiar, `Esc` limpiar búsqueda.

## Estructura

```text
conversor-dali/
├── assets/
│   └── README.md
├── data/
│   └── .gitkeep
├── src/
│   ├── controllers/
│   │   └── app_controller.py
│   ├── models/
│   │   ├── converter.py
│   │   └── unit.py
│   ├── services/
│   │   ├── currency_service.py
│   │   └── history_service.py
│   ├── views/
│   │   └── app_view.py
│   └── config.py
├── main.py
├── README.md
└── requirements.txt
```

## Módulos

- `main.py`: punto de entrada. Crea la vista, el controlador e inicia el loop de CustomTkinter.
- `src/config.py`: constantes visuales, rutas, tipografías y paleta de color.
- `src/models/unit.py`: catálogo de categorías, unidades y factores base.
- `src/models/converter.py`: motor de conversión para factores, temperatura y monedas.
- `src/services/currency_service.py`: consumo de API, caché local y fallback interno.
- `src/services/history_service.py`: lectura/escritura del historial persistente.
- `src/controllers/app_controller.py`: orquesta eventos de UI, conversiones, historial y monedas.
- `src/views/app_view.py`: interfaz CustomTkinter y microinteracciones visuales.

## Instalación

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Si tu sistema no tiene JetBrains Mono, CustomTkinter usará una fuente alternativa. Para obtener el look previsto, instala JetBrains Mono antes de ejecutar la app.

## Monedas y caché

La app consulta `https://open.er-api.com/v6/latest/PEN` para obtener tasas con base en Sol peruano. Si la API falla, intenta leer `data/rates_cache.json`. Si todavía no existe caché, usa un fallback interno para mantener la app funcional sin conexión.

`data/rates_cache.json` y `data/history.json` son archivos locales generados en ejecución. Están excluidos en `.gitignore` y no deben subirse a GitHub.

## Seguridad

- No hay claves API, tokens ni contraseñas en el repositorio.
- La API de monedas se consulta por HTTPS contra una URL fija.
- Las tasas externas se validan antes de usarse: base `PEN`, valores numéricos, finitos y positivos.
- El historial local limita longitud de campos y elimina saltos de línea para evitar datos inesperados.
- La caché y el historial se escriben de forma atómica para reducir corrupción de archivos.
- Consulta `SECURITY.md` antes de publicar o empaquetar.

## Generar un .exe con PyInstaller

Desde el entorno virtual activo:

```powershell
pyinstaller --noconfirm --clean --windowed --name DALIUnitConverter --add-data "data;data" --add-data "assets;assets" main.py
```

El ejecutable quedará en:

```text
dist/DALIUnitConverter/DALIUnitConverter.exe
```

Si prefieres un único archivo:

```powershell
pyinstaller --noconfirm --clean --onefile --windowed --name DALIUnitConverter --add-data "data;data" --add-data "assets;assets" main.py
```

## Decisiones de diseño

- MVC: el controlador es el mediador para evitar lógica de negocio dentro de la vista.
- Tasas PEN: la conversión de monedas normaliza todos los importes a PEN y luego convierte a la moneda destino.
- Caché JSON: se eligió JSON para que el historial y las tasas sean auditables y fáciles de borrar manualmente.
- Símbolos de categoría: se usan símbolos de texto para evitar assets obligatorios y simplificar PyInstaller.
- Microanimaciones: CustomTkinter no expone animación CSS, así que se simulan con `after()` y cambios progresivos de color.
