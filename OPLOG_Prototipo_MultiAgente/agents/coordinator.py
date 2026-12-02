
from agents.orders_agent import (
    validar_pedido,
    establecer_prioridad
)

from agents.inventory_agent import verificar_inventario

from agents.resources_agent import (
    asignar_recursos,
    liberar_recursos
)

from agents.dispatch_agent import organizar_despacho

from database import guardar_pedido


def coordinar_operacion(codigo, productos):

    actividad = []

    # 1. Agente coordinador
    actividad.append({
        "agente": "Agente Coordinador",
        "accion": "Recibió el pedido y comenzó la coordinación.",
        "estado": "En proceso"
    })

    # 2. Agente de pedidos
    validacion = validar_pedido(codigo, productos)

    actividad.append({
        "agente": "Agente de Pedidos",
        "accion": validacion["mensaje"],
        "estado": "Correcto" if validacion["valido"] else "Error"
    })

    if not validacion["valido"]:
        return {
            "exitoso": False,
            "etapa": "Validación",
            "mensaje": validacion["mensaje"],
            "actividad_agentes": actividad
        }

    # 3. Agente de inventario
    inventario = verificar_inventario(productos)

    actividad.append({
        "agente": "Agente de Inventario",
        "accion": (
            "Verificó la disponibilidad de los productos solicitados."
        ),
        "estado": (
            "Disponible"
            if inventario["pedido_completo"]
            else "Stock insuficiente"
        ),
        "detalles": inventario["resultados"]
    })

    if not inventario["pedido_completo"]:
        return {
            "exitoso": False,
            "etapa": "Inventario",
            "mensaje": "No hay suficiente inventario.",
            "detalles": inventario["resultados"],
            "actividad_agentes": actividad
        }

    # 4. Determinar prioridad
    cantidad_total = sum(productos.values())
    prioridad = establecer_prioridad(cantidad_total)

    actividad.append({
        "agente": "Agente de Pedidos",
        "accion": f"Determinó la prioridad del pedido: {prioridad}.",
        "estado": "Correcto"
    })

    # 5. Agente de recursos
    recursos = asignar_recursos()

    actividad.append({
        "agente": "Agente de Recursos",
        "accion": recursos["mensaje"],
        "estado": "Asignado" if recursos["asignado"] else "No disponible"
    })

    if not recursos["asignado"]:
        return {
            "exitoso": False,
            "etapa": "Recursos",
            "mensaje": recursos["mensaje"],
            "actividad_agentes": actividad
        }

    try:

        # 6. Registrar pedido
        guardar_pedido(codigo, prioridad, productos)

        actividad.append({
            "agente": "Agente Coordinador",
            "accion": "Registró el pedido en la base de datos.",
            "estado": "Correcto"
        })

        # 7. Agente de despacho
        despacho = organizar_despacho(codigo)

        actividad.append({
            "agente": "Agente de Despacho",
            "accion": despacho["mensaje"],
            "estado": (
                "Despachado"
                if despacho["despachado"]
                else "Error"
            )
        })

        if not despacho["despachado"]:
            return {
                "exitoso": False,
                "etapa": "Despacho",
                "mensaje": despacho["mensaje"],
                "actividad_agentes": actividad
            }

        actividad.append({
            "agente": "Agente Coordinador",
            "accion": "La operación logística finalizó correctamente.",
            "estado": "Completado"
        })

        return {
            "exitoso": True,
            "codigo": codigo,
            "prioridad": prioridad,
            "inventario": inventario["resultados"],
            "recursos": recursos,
            "despacho": despacho,
            "actividad_agentes": actividad,
            "mensaje": "Operación logística completada correctamente."
        }

    except Exception as error:

        actividad.append({
            "agente": "Agente Coordinador",
            "accion": f"Se produjo un error: {error}",
            "estado": "Error"
        })

        return {
            "exitoso": False,
            "etapa": "Procesamiento",
            "mensaje": str(error),
            "actividad_agentes": actividad
        }

    finally:

        # Liberar recursos al finalizar la operación
        liberar_recursos()

        actividad.append({
            "agente": "Agente de Recursos",
            "accion": "Liberó los recursos para futuras operaciones.",
            "estado": "Disponible"
        })
