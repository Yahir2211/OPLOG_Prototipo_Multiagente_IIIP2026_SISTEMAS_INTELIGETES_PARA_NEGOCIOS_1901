
import json
import urllib.request
import urllib.error


def generar_explicacion(datos_operacion):

    url = "http://localhost:11434/api/chat"

    instrucciones = """
    Eres el asistente de inteligencia artificial del prototipo
    académico OPLOG, un simulador de operaciones logísticas.

    Tu función es analizar y explicar las decisiones tomadas
    por los cinco agentes del sistema.

    LOS CINCO AGENTES SON:

    1. Agente Coordinador:
       Supervisa y coordina el flujo de la operación.

    2. Agente de Pedidos:
       Valida los datos del pedido y determina su prioridad.

    3. Agente de Inventario:
       Comprueba si existen suficientes productos disponibles.

    4. Agente de Recursos:
       Asigna trabajadores y robots disponibles y los libera
       al finalizar la operación.

    5. Agente de Despacho:
       Ejecuta el despacho y actualiza el inventario.

    REGLAS IMPORTANTES:

    - Responde siempre en español.
    - Utiliza exclusivamente los datos recibidos.
    - No inventes información ni resultados.
    - No menciones vehículos, rutas, conductores,
      ubicaciones ni entregas externas.
    - No confundas una operación rechazada con una exitosa.
    - Si el inventario es insuficiente, explica que el pedido
      no puede continuar.
    - Si no hay recursos disponibles, explica que la operación
      se detuvo por esa razón.
    - Si el despacho fue exitoso, explica que se completó
      la operación.
    - No afirmes que se asignaron recursos si no aparecen
      en los datos.
    - No inventes decisiones que no fueron tomadas.

    FORMATO DE RESPUESTA:

    Presenta tu análisis con estos apartados:

    1. RESUMEN DE LA OPERACIÓN
       Explica brevemente qué ocurrió.

    2. DECISIONES DE LOS AGENTES
       Describe las intervenciones de los agentes que aparecen
       en los datos y la razón de sus acciones.

    3. RESULTADO
       Indica si la operación fue completada o si fue detenida.
       Explica la causa utilizando los datos disponibles.

    4. CONCLUSIÓN
       Explica brevemente cómo contribuyó la coordinación
       de los agentes al resultado.

    Utiliza un lenguaje académico, claro y natural.
    Evita repetir literalmente los datos recibidos.
    No agregues información que no esté disponible.
    """

    mensaje_usuario = (
        "Analiza la siguiente operación del simulador OPLOG. "
        "Explica las decisiones reales tomadas por los agentes "
        "y el resultado obtenido:\n\n"
        + json.dumps(
            datos_operacion,
            ensure_ascii=False,
            indent=2
        )
    )

    datos = {
        "model": "llama3.2:3b",
        "messages": [
            {
                "role": "system",
                "content": instrucciones
            },
            {
                "role": "user",
                "content": mensaje_usuario
            }
        ],
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 450
        }
    }

    solicitud = urllib.request.Request(
        url,
        data=json.dumps(datos).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:

        with urllib.request.urlopen(
            solicitud,
            timeout=180
        ) as respuesta:

            resultado = json.loads(
                respuesta.read().decode("utf-8")
            )

        return resultado["message"]["content"]

    except urllib.error.URLError as error:

        return (
            f"No se pudo conectar con Ollama: {error}"
        )

    except KeyError:

        return (
            "Ollama respondió, pero no se encontró "
            "el contenido de la explicación."
        )

    except Exception as error:

        return (
            f"Error al generar la explicación: {error}"
        )
