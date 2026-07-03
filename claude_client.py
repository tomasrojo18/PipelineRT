"""
Cliente delgado sobre la API de Anthropic (Claude).

Se mantiene separado del resto del pipeline para poder:
1. Cambiar de proveedor de IA (OpenAI, Gemini, etc.) sin tocar la lógica
   de negocio, solo reimplementando esta capa.
2. Mockear las llamadas fácilmente en los tests, sin golpear la API real.
"""

import json
import os
import urllib.request
import urllib.error


class ClaudeAPIError(Exception):
    """Error al comunicarse con la API de Claude."""


class ClaudeClient:
    API_URL = "https://api.anthropic.com/v1/messages"
    DEFAULT_MODEL = "claude-sonnet-4-5"

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ClaudeAPIError(
                "No se encontró ANTHROPIC_API_KEY. "
                "Configurala como variable de entorno o pasala al constructor."
            )
        self.model = model or self.DEFAULT_MODEL

    def generate(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
        """
        Envía un prompt a la API de Claude y devuelve el texto de la respuesta.

        Levanta ClaudeAPIError si la request falla o la respuesta es inválida.
        """
        payload = {
            "model": self.model,
            "max_tokens": max_tokens,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }

        request = urllib.request.Request(
            self.API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="ignore")
            raise ClaudeAPIError(f"Error HTTP {e.code} de la API: {body}") from e
        except urllib.error.URLError as e:
            raise ClaudeAPIError(f"Error de red al llamar a la API: {e}") from e

        try:
            return "".join(
                block["text"] for block in data["content"] if block.get("type") == "text"
            )
        except (KeyError, TypeError) as e:
            raise ClaudeAPIError(f"Respuesta inesperada de la API: {data}") from e
