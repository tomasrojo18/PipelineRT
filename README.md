# 🤖 AI Content Pipeline

Pipeline que genera contenido para redes sociales (Twitter/X, LinkedIn,
Instagram) a partir de un solo tema, usando la API de Claude. Pensado para
automatizar la primera versión de un copy y ahorrar tiempo de escritura
manual — no para reemplazar la revisión humana antes de publicar.

## 🧠 Por qué está hecho así

- **Prompts separados del código** (`prompts/content_prompts.py`): permite
  iterar y mejorar el prompt engineering sin tocar la lógica del programa,
  y reusar los mismos templates en otros scripts.
- **Cliente de API aislado** (`claude_client.py`): si mañana hay que migrar
  a otro proveedor (GPT, Gemini) o usar el SDK oficial, solo se toca este
  archivo, no el resto del pipeline.
- **Salida forzada a JSON estructurado**: en vez de pedirle texto libre al
  modelo y parsear con regex (frágil), el prompt le pide un JSON con un
  esquema fijo. Esto hace que el pipeline sea confiable y fácil de conectar
  a otras herramientas (por ejemplo, publicar directo a una API de redes
  sociales).
- **Tests con mocks**: los tests no dependen de tener una API key real ni
  de gastar tokens — se testea toda la lógica (parseo, limpieza de
  markdown, manejo de errores) simulando la respuesta del modelo.

## 📂 Estructura

```
ai-content-pipeline/
├── content_pipeline.py       # Orquestador principal (CLI)
├── claude_client.py          # Cliente delgado sobre la API de Anthropic
├── prompts/
│   └── content_prompts.py    # Prompts reutilizables
├── tests/
│   └── test_pipeline.py      # 11 tests con mocks
└── requirements.txt
```

## ▶️ Cómo usarlo

1. Conseguí una API key en [console.anthropic.com](https://console.anthropic.com)
2. Configurala como variable de entorno:
   ```bash
   export ANTHROPIC_API_KEY="tu-api-key"
   ```
3. Corré el pipeline:
   ```bash
   python content_pipeline.py \
     --topic "Lanzamiento de nueva función de automatización" \
     --tone profesional \
     --points "Disponible desde hoy" "Gratis para todos los usuarios" \
     --output resultado.json
   ```

Esto imprime en consola el contenido adaptado a cada red y, si se pasa
`--output`, lo guarda también en un JSON.

## 🧪 Correr los tests

```bash
python -m unittest tests.test_pipeline -v
```

No necesitás una API key para correr los tests — usan mocks para simular
las respuestas del modelo y validar toda la lógica del pipeline.

## 📌 Posibles mejoras futuras

- Integrar publicación automática a las APIs de cada red social.
- Agregar `build_variation_prompt` al CLI para generar variantes A/B de un
  post ya existente (la función ya está lista en `prompts/`).
- Cachear resultados para no regenerar contenido idéntico dos veces.
- Migrar el cliente HTTP manual al SDK oficial `anthropic` si el proyecto
  crece.

---

Proyecto desarrollado por **Tomás Rojo** — explorando pipelines de
automatización de contenido con IA.
