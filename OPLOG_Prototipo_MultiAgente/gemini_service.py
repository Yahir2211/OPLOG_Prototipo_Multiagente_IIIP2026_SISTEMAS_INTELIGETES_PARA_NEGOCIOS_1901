
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "No se encontró GEMINI_API_KEY en el archivo .env"
    )

cliente = genai.Client(api_key=API_KEY)


def generar_explicacion(datos_operacion):

    respuesta = cliente.models.generate_content(
        model="gemini-3.8-flash",
        contents=f"""
        Eres un asistente inteligente de operaciones logísticas.

        Analiza la siguiente operación del simulador OPLOG:

        {datos_operacion}

        Explica brevemente:
        1. Qué decisión tomó el sistema.
        2. Por qué se tomó esa decisión.
        3. Qué resultado obtuvo la operación.

        No inventes datos que no estén incluidos.
        """
    )

    return respuesta.text
