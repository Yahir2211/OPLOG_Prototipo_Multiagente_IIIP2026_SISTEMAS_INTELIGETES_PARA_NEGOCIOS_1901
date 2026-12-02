
def validar_pedido(codigo, productos):

    if not codigo or not codigo.strip():
        return {
            "valido": False,
            "mensaje": "El código del pedido es obligatorio."
        }

    if not productos:
        return {
            "valido": False,
            "mensaje": "El pedido debe contener al menos un producto."
        }

    for nombre, cantidad in productos.items():

        if not nombre or not nombre.strip():
            return {
                "valido": False,
                "mensaje": "Hay un producto sin nombre."
            }

        if not isinstance(cantidad, int) or cantidad <= 0:
            return {
                "valido": False,
                "mensaje": f"La cantidad de {nombre} debe ser mayor que cero."
            }

    return {
        "valido": True,
        "mensaje": "Pedido validado correctamente."
    }


def establecer_prioridad(cantidad_productos):

    if cantidad_productos >= 8:
        return "Alta"

    elif cantidad_productos >= 4:
        return "Media"

    return "Normal"
