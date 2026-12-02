
from database import conectar


def verificar_inventario(productos_solicitados):

    conexion = conectar()
    cursor = conexion.cursor()

    resultados = []
    pedido_completo = True

    for nombre, cantidad in productos_solicitados.items():

        cursor.execute("""
            SELECT stock
            FROM productos
            WHERE nombre = ?
        """, (nombre,))

        producto = cursor.fetchone()

        if producto is None:

            resultados.append({
                "producto": nombre,
                "solicitado": cantidad,
                "disponible": 0,
                "estado": "Producto no registrado"
            })

            pedido_completo = False
            continue

        stock = producto["stock"]

        if stock >= cantidad:
            estado = "Disponible"

        else:
            estado = "Stock insuficiente"
            pedido_completo = False

        resultados.append({
            "producto": nombre,
            "solicitado": cantidad,
            "disponible": stock,
            "estado": estado
        })

    conexion.close()

    return {
        "pedido_completo": pedido_completo,
        "resultados": resultados
    }
