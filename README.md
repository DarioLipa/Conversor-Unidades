# 🧮 Conversor de Unidades Dali PE - Modern Python GUI

Una aplicación de escritorio moderna para convertir unidades y monedas, construida con **Python 3.11+** y **CustomTkinter**, siguiendo el patrón de diseño **MVC (Modelo-Vista-Controlador)**.

Incluye conversión en tiempo real, modo oscuro/claro, historial persistente, búsqueda de unidades, caché local de monedas y una interfaz visual estilo **AI / tech**.

## 🎨 Vista Previa (ASCII)

```text
 _________________________________________________
| DALI                         [ Actualizar ] [☀] |
|_________________________________________________|
| Categorías        |  $ Monedas                   |
|                   |  Tasas PEN · API remota      |
| [ $ Monedas    ]  |______________________________|
| [ L Longitud   ]  |                              |
| [ M Peso/Masa  ]  |   Valor origen      Resultado|
| [ T Temperatura]  |   [ 100.00     ] ⇄ [ 27.00 ] |
| [ V Velocidad  ]  |   [ PEN        ]   [ USD   ] |
| [ A Área       ]  |______________________________|
| [ Vol Volumen  ]  |  Filtrar unidades... [Copiar]|
|                   |                              |
| Modo claro        |  Historial reciente           |
|___________________|  Monedas: 100 PEN → 27 USD   |
 -------------------------------------------------
```

## 🚀 Instalación y Uso

### 1. Requisitos

- Python **3.11 o superior** instalado.
- Entorno virtual recomendado.
- Conexión a internet opcional para actualizar monedas.

### 2. Pasos para ejecutar

```powershell
# Navegar a la carpeta del proyecto
cd C:\xampp\htdocs\conversor-dali

# Crear y activar entorno virtual
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar la aplicación
python main.py
```

## ⚙️ Características Técnicas

- **CustomTkinter**: interfaz moderna con soporte nativo para Dark y Light mode.
- **Diseño AI / tech**: paleta oscura con acentos en violeta `#7C3AED` y azul `#00AAFF`.
- **Arquitectura MVC**: separación clara entre modelos, vista, controlador y servicios.
- **Conversión en tiempo real**: el resultado se actualiza mientras el usuario escribe.
- **Soporte de teclado**: atajos para enfocar entrada, buscar, copiar e intercambiar unidades.
- **Monedas con internet**: consulta tasas desde una API REST gratuita con base en PEN.
- **Caché local**: si la API falla, usa `data/rates_cache.json` o tasas internas de respaldo.
- **Historial persistente**: guarda las últimas 10 conversiones en JSON local.
- **Manejo de errores**: entradas inválidas, API caída, datos corruptos y overflow.

## 🧩 Categorías Soportadas

- **Longitud**: km, m, cm, mm, milla, pie, pulgada, yarda.
- **Peso/Masa**: kg, g, mg, lb, oz, tonelada.
- **Temperatura**: Celsius, Fahrenheit, Kelvin.
- **Monedas**: USD, PEN, EUR, GBP, JPY, BRL, CLP, BOB.
- **Velocidad**: km/h, m/s, mph, nudos.
- **Área**: m², km², hectárea, pie², acre.
- **Volumen**: litro, ml, m³, galón, onza líquida.

## ⌨️ Atajos de Teclado

```text
Ctrl + L  -> Enfocar campo de entrada
Ctrl + F  -> Enfocar búsqueda de unidades
Ctrl + S  -> Intercambiar unidades
Ctrl + C  -> Copiar resultado
Esc       -> Limpiar búsqueda
```

## 🏗️ Estructura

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
│   ├── utils/
│   │   └── __init__.py
│   ├── views/
│   │   └── app_view.py
│   └── config.py
├── main.py
├── README.md
├── SECURITY.md
└── requirements.txt
```

## 📦 Módulos

- `main.py`: punto de entrada. Crea la vista, el controlador e inicia el loop de CustomTkinter.
- `src/config.py`: constantes visuales, rutas, tipografías y paleta de color.
- `src/models/unit.py`: catálogo de categorías, unidades y factores base.
- `src/models/converter.py`: motor de conversión para factores, temperatura y monedas.
- `src/services/currency_service.py`: consumo de API, caché local y fallback interno.
- `src/services/history_service.py`: lectura/escritura del historial persistente.
- `src/controllers/app_controller.py`: orquesta eventos de UI, conversiones, historial y monedas.
- `src/views/app_view.py`: interfaz CustomTkinter y microinteracciones visuales.

Si tu sistema no tiene JetBrains Mono, CustomTkinter usará una fuente alternativa. Para obtener el look previsto, instala JetBrains Mono antes de ejecutar la app.

## 🌐 Monedas y Caché

La app consulta `https://open.er-api.com/v6/latest/PEN` para obtener tasas con base en Sol peruano. Si la API falla, intenta leer `data/rates_cache.json`. Si todavía no existe caché, usa un fallback interno para mantener la app funcional sin conexión.

`data/rates_cache.json` y `data/history.json` son archivos locales generados en ejecución. Están excluidos en `.gitignore` y no deben subirse a GitHub.

## 🔐 Seguridad

- No hay claves API, tokens ni contraseñas en el repositorio.
- La API de monedas se consulta por HTTPS contra una URL fija.
- Las tasas externas se validan antes de usarse: base `PEN`, valores numéricos, finitos y positivos.
- El historial local limita longitud de campos y elimina saltos de línea para evitar datos inesperados.
- La caché y el historial se escriben de forma atómica para reducir corrupción de archivos.
- Consulta `SECURITY.md` antes de publicar o empaquetar.

## 📤 Generar un .exe con PyInstaller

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

## 🛠️ Decisiones de Diseño

- MVC: el controlador es el mediador para evitar lógica de negocio dentro de la vista.
- Tasas PEN: la conversión de monedas normaliza todos los importes a PEN y luego convierte a la moneda destino.
- Caché JSON: se eligió JSON para que el historial y las tasas sean auditables y fáciles de borrar manualmente.
- Símbolos de categoría: se usan símbolos de texto para evitar assets obligatorios y simplificar PyInstaller.
- Microanimaciones: CustomTkinter no expone animación CSS, así que se simulan con `after()` y cambios progresivos de color.

## ✅ Estado del Proyecto

Proyecto listo para ejecutar, empaquetar y publicar como aplicación de escritorio.
