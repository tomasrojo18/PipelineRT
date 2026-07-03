"""
Prompts reutilizables para el pipeline de generación de contenido.

La idea de tenerlos separados del código es poder iterar y mejorar el
"prompt engineering" sin tocar la lógica del programa — y poder reusar
los mismos templates en distintos scripts o canales.
"""

SYSTEM_PROMPT = """Sos un estratega de contenido para redes sociales, \
especializado en adaptar una misma idea a distintos formatos y audiencias. \
Escribís en español rioplatense, tono profesional pero cercano. \
Nunca inventás datos, estadísticas o citas que no te dieron explícitamente. \
Respondé SIEMPRE en JSON válido, sin texto adicional antes o después."""


def build_content_prompt(topic: str, tone: str, key_points: list[str]) -> str:
    """
    Arma el prompt para generar contenido multi-canal a partir de un tema.

    Args:
        topic: El tema central del contenido (ej: "lanzamiento de nuevo producto")
        tone: Tono deseado (ej: "profesional", "cercano", "divertido")
        key_points: Puntos clave que el contenido debe incluir

    Returns:
        El prompt formateado, listo para enviar al modelo.
    """
    points_str = "\n".join(f"- {p}" for p in key_points) if key_points else "(ninguno específico)"

    return f"""Generá contenido para redes sociales sobre el siguiente tema.

TEMA: {topic}
TONO: {tone}
PUNTOS CLAVE A INCLUIR:
{points_str}

Generá una pieza de contenido adaptada a cada uno de estos 3 canales:
1. Twitter/X: máximo 280 caracteres, directo, puede usar 1-2 hashtags.
2. LinkedIn: más extenso (150-300 palabras), profesional, con una pregunta
   al final para generar engagement.
3. Instagram: caption cercana, con emojis moderados, y una lista de
   5 a 8 hashtags relevantes al final.

Respondé ÚNICAMENTE con un JSON con esta estructura exacta, sin explicación
adicional ni markdown:

{{
  "twitter": "texto del post",
  "linkedin": "texto del post",
  "instagram": {{
    "caption": "texto de la caption",
    "hashtags": ["hashtag1", "hashtag2"]
  }}
}}
"""


def build_variation_prompt(original_post: str, platform: str, n_variations: int = 3) -> str:
    """
    Arma el prompt para generar variaciones de un post ya existente,
    útil para A/B testing de copys.
    """
    return f"""Tenés el siguiente post para {platform}:

"{original_post}"

Generá {n_variations} variaciones del mismo mensaje, manteniendo la idea
central pero cambiando el enfoque, el gancho inicial o el llamado a la
acción. Cada variación debe seguir siendo apta para {platform}.

Respondé ÚNICAMENTE con un JSON con esta estructura:

{{
  "variations": ["variación 1", "variación 2", "variación 3"]
}}
"""
