
from database import despachar_pedido


def organizar_despacho(codigo_pedido):

    try:
        resultado = despachar_pedido(codigo_pedido)

        return {
            "despachado": True,
            "codigo": codigo_pedido,
            "estado": "Despachado",
            "mensaje": resultado["mensaje"]
        }

    except Exception as error:

        return {
            "despachado": False,
            "codigo": codigo_pedido,
            "mensaje": str(error)
        }
