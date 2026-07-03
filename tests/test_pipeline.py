import json
import sys
import os
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from claude_client import ClaudeClient, ClaudeAPIError
from content_pipeline import generate_content
from prompts.content_prompts import build_content_prompt, build_variation_prompt


class TestPromptBuilding(unittest.TestCase):
    def test_build_content_prompt_incluye_el_tema(self):
        prompt = build_content_prompt("Lanzamiento de producto", "profesional", [])
        self.assertIn("Lanzamiento de producto", prompt)

    def test_build_content_prompt_incluye_puntos_clave(self):
        prompt = build_content_prompt(
            "Tema", "cercano", ["Punto A", "Punto B"]
        )
        self.assertIn("Punto A", prompt)
        self.assertIn("Punto B", prompt)

    def test_build_content_prompt_sin_puntos_no_rompe(self):
        prompt = build_content_prompt("Tema", "profesional", [])
        self.assertIn("ninguno específico", prompt)

    def test_build_variation_prompt_incluye_cantidad(self):
        prompt = build_variation_prompt("Post original", "Twitter", n_variations=5)
        self.assertIn("5 variaciones", prompt)


class TestClaudeClient(unittest.TestCase):
    def test_falla_sin_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ClaudeAPIError):
                ClaudeClient(api_key=None)

    def test_usa_api_key_del_constructor(self):
        client = ClaudeClient(api_key="test-key-123")
        self.assertEqual(client.api_key, "test-key-123")

    def test_usa_modelo_por_defecto(self):
        client = ClaudeClient(api_key="test-key")
        self.assertEqual(client.model, ClaudeClient.DEFAULT_MODEL)

    def test_permite_override_de_modelo(self):
        client = ClaudeClient(api_key="test-key", model="claude-otro-modelo")
        self.assertEqual(client.model, "claude-otro-modelo")


class TestGenerateContent(unittest.TestCase):
    def setUp(self):
        self.client = ClaudeClient(api_key="test-key")

    def test_parsea_respuesta_json_valida(self):
        mock_response = json.dumps({
            "twitter": "Post de prueba #test",
            "linkedin": "Post más largo para LinkedIn",
            "instagram": {"caption": "Caption con emojis", "hashtags": ["test", "demo"]},
        })

        with patch.object(self.client, "generate", return_value=mock_response):
            result = generate_content(self.client, "Tema de prueba", "profesional", [])

        self.assertEqual(result["twitter"], "Post de prueba #test")
        self.assertIn("linkedin", result)
        self.assertEqual(result["instagram"]["hashtags"], ["test", "demo"])

    def test_limpia_bloques_markdown_en_la_respuesta(self):
        mock_response = "```json\n" + json.dumps({
            "twitter": "Post",
            "linkedin": "Post largo",
            "instagram": {"caption": "Caption", "hashtags": []},
        }) + "\n```"

        with patch.object(self.client, "generate", return_value=mock_response):
            result = generate_content(self.client, "Tema", "profesional", [])

        self.assertEqual(result["twitter"], "Post")

    def test_json_invalido_levanta_value_error(self):
        with patch.object(self.client, "generate", return_value="esto no es json"):
            with self.assertRaises(ValueError):
                generate_content(self.client, "Tema", "profesional", [])


if __name__ == "__main__":
    unittest.main()
