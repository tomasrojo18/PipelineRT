"""
Pipeline de generación de contenido multi-canal.

Uso:
    python content_pipeline.py --topic "Lanzamiento de nueva función" \
        --tone profesional \
        --points "Disponible desde hoy" "Gratis para todos los usuarios"

Requiere la variable de entorno ANTHROPIC_API_KEY configurada.
"""

import argparse
import json
import sys

from claude_client import ClaudeClient, ClaudeAPIError
from prompts.content_prompts import SYSTEM_PROMPT, build_content_prompt


def generate_content(client: ClaudeClient, topic: str, tone: str, key_points: list[str]) -> dict:
    """
    Genera contenido para Twitter, LinkedIn e Instagram a partir de un tema.

    Devuelve un dict ya parseado. Levanta ValueError si el modelo no
    devuelve un JSON válido (pasa raramente, pero hay que manejarlo).
    """
    prompt = build_content_prompt(topic, tone, key_points)
    raw_response = client.generate(SYSTEM_PROMPT, prompt)

    cleaned = raw_response.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.startswith("json"):
            cleaned = cleaned[4:]
        cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"El modelo no devolvió un JSON válido. Respuesta cruda:\n{raw_response}"
        ) from e


def print_content(content: dict) -> None:
    print("\n=== TWITTER/X ===")
    print(content.get("twitter", "(sin contenido)"))

    print("\n=== LINKEDIN ===")
    print(content.get("linkedin", "(sin contenido)"))

    print("\n=== INSTAGRAM ===")
    instagram = content.get("instagram", {})
    print(instagram.get("caption", "(sin contenido)"))
    hashtags = instagram.get("hashtags", [])
    if hashtags:
        print(" ".join(f"#{tag}" for tag in hashtags))


def main():
    parser = argparse.ArgumentParser(description="Genera contenido multi-canal usando Claude")
    parser.add_argument("--topic", required=True, help="Tema central del contenido")
    parser.add_argument("--tone", default="profesional", help="Tono deseado")
    parser.add_argument("--points", nargs="*", default=[], help="Puntos clave a incluir")
    parser.add_argument("--output", help="Archivo JSON de salida (opcional)")
    args = parser.parse_args()

    try:
        client = ClaudeClient()
        content = generate_content(client, args.topic, args.tone, args.points)
    except (ClaudeAPIError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    print_content(content)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(content, f, ensure_ascii=False, indent=2)
        print(f"\nGuardado en {args.output}")


if __name__ == "__main__":
    main()
