
from typing import TypedDict, Any

from langgraph.graph import StateGraph, END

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


# ==========================================
# ESTADO COMPARTIDO DE LA OPERACIÓN
# ==========================================

class EstadoOperacion(TypedDict, total=False):

    codigo: str
    productos: dict

    validacion: dict
    prioridad: str
    inventario: dict
    recursos: dict
    despacho: dict

    actividad_agentes: list
    resultado: dict


# ==========================================
# NODO 1: AGENTE COORDINADOR
# ==========================================

def agente_coordinador(estado: EstadoOperacion):

    actividad = list(
        estado.get("actividad_agentes", [])
    )

    actividad.append({
        "agente": "Agente Coordinador",
        "accion": "Recibió el pedido e inició la coordinación de los agentes.",
        "estado": "En proceso"
    })

    return {
        "actividad_agentes": actividad
    }


# ==========================================
# NODO 2: AGENTE DE PEDIDOS
# ==========================================

def agente_pedidos(estado: EstadoOperacion):

    codigo = estado["codigo"]
    productos = estado["productos"]

    actividad = list(
        estado.get("actividad_agentes", [])
    )

    validacion = validar_pedido(
        codigo,
        productos
    )

    if not validacion["valido"]:

        actividad.append({
            "agente": "Agente de Pedidos",
            "accion": validacion["mensaje"],
            "estado": "Error"
        })

        return {
            "validacion": validacion,
            "actividad_agentes": actividad,
            "resultado": {
                "exitoso": False,
                "etapa": "Validación",
                "mensaje": validacion["mensaje"],
                "actividad_agentes": actividad
            }
        }

    prioridad = establecer_prioridad(
        sum(productos.values())
    )

    actividad.append({
        "agente": "Agente de Pedidos",
        "accion": validacion["mensaje"],
        "estado": "Correcto"
    })

    actividad.append({
        "agente": "Agente de Pedidos",
        "accion": f"Determinó la prioridad del pedido: {prioridad}.",
        "estado": "Correcto"
    })

    return {
        "validacion": validacion,
        "prioridad": prioridad,
        "actividad_agentes": actividad
    }


# ==========================================
# NODO 3: AGENTE DE INVENTARIO
# ==========================================

def agente_inventario(estado: EstadoOperacion):

    inventario = verificar_inventario(
        estado["productos"]
    )

    actividad = list(
        estado.get("actividad_agentes", [])
    )

    actividad.append({
        "agente": "Agente de Inventario",
        "accion": "Verificó la disponibilidad de los productos solicitados.",
        "estado": (
            "Disponible"
            if inventario["pedido_completo"]
            else "Stock insuficiente"
        ),
        "detalles": inventario["resultados"]
    })

    actualizacion = {
        "inventario": inventario,
        "actividad_agentes": actividad
    }

    if not inventario["pedido_completo"]:

        actualizacion["resultado"] = {
            "exitoso": False,
            "etapa": "Inventario",
            "mensaje": "No hay suficiente inventario.",
            "detalles": inventario["resultados"],
            "actividad_agentes": actividad
        }

    return actualizacion


# ==========================================
# NODO 4: AGENTE DE RECURSOS
# ==========================================

def agente_recursos(estado: EstadoOperacion):

    recursos = asignar_recursos()

    actividad = list(
        estado.get("actividad_agentes", [])
    )

    actividad.append({
        "agente": "Agente de Recursos",
        "accion": recursos["mensaje"],
        "estado": (
            "Asignado"
            if recursos["asignado"]
            else "No disponible"
        )
    })

    actualizacion = {
        "recursos": recursos,
        "actividad_agentes": actividad
    }

    if not recursos["asignado"]:

        actualizacion["resultado"] = {
            "exitoso": False,
            "etapa": "Recursos",
            "mensaje": recursos["mensaje"],
            "actividad_agentes": actividad
        }

    return actualizacion


# ==========================================
# NODO 5: AGENTE DE DESPACHO
# ==========================================

def agente_despacho(estado: EstadoOperacion):

    actividad = list(
        estado.get("actividad_agentes", [])
    )

    try:

        # Registrar pedido en SQLite
        guardar_pedido(
            estado["codigo"],
            estado["prioridad"],
            estado["productos"]
        )

        actividad.append({
            "agente": "Agente Coordinador",
            "accion": "Registró el pedido en la base de datos.",
            "estado": "Correcto"
        })

        # Ejecutar despacho
        despacho = organizar_despacho(
            estado["codigo"]
        )

        actividad.append({
            "agente": "Agente de Despacho",
            "accion": despacho["mensaje"],
            "estado": (
                "Despachado"
                if despacho["despachado"]
                else "Error"
            )
        })

        if despacho["despachado"]:

            mensaje = "Operación logística completada correctamente."

        else:

            mensaje = despacho["mensaje"]

        resultado = {
            "exitoso": despacho["despachado"],
            "codigo": estado["codigo"],
            "prioridad": estado["prioridad"],
            "inventario": estado["inventario"]["resultados"],
            "recursos": estado["recursos"],
            "despacho": despacho,
            "mensaje": mensaje
        }

    except Exception as error:

        resultado = {
            "exitoso": False,
            "etapa": "Procesamiento",
            "mensaje": str(error)
        }

    finally:

        # Liberar los recursos utilizados
        liberar_recursos()

        actividad.append({
            "agente": "Agente de Recursos",
            "accion": "Liberó los recursos para futuras operaciones.",
            "estado": "Disponible"
        })

    actividad.append({
        "agente": "Agente Coordinador",
        "accion": (
            "La operación logística finalizó correctamente."
            if resultado["exitoso"]
            else "La operación logística finalizó con inconvenientes."
        ),
        "estado": (
            "Completado"
            if resultado["exitoso"]
            else "Revisar"
        )
    })

    resultado["actividad_agentes"] = actividad

    return {
        "despacho": resultado.get("despacho", {}),
        "actividad_agentes": actividad,
        "resultado": resultado
    }


# ==========================================
# CONDICIONES DE NAVEGACIÓN
# ==========================================

def verificar_pedido(estado: EstadoOperacion):

    if not estado["validacion"]["valido"]:
        return END

    return "inventario"


def verificar_inventario_disponible(estado: EstadoOperacion):

    if not estado["inventario"]["pedido_completo"]:
        return END

    return "recursos"


def verificar_recursos_disponibles(estado: EstadoOperacion):

    if not estado["recursos"]["asignado"]:
        return END

    return "despacho"


# ==========================================
# CONSTRUCCIÓN DEL GRAFO LANGGRAPH
# ==========================================

def crear_flujo():

    flujo = StateGraph(EstadoOperacion)

    # Registrar los cinco nodos
    flujo.add_node(
        "coordinador",
        agente_coordinador
    )

    flujo.add_node(
        "pedidos",
        agente_pedidos
    )

    flujo.add_node(
        "inventario",
        agente_inventario
    )

    flujo.add_node(
        "recursos",
        agente_recursos
    )

    flujo.add_node(
        "despacho",
        agente_despacho
    )

    # Punto inicial
    flujo.set_entry_point("coordinador")

    # Conexiones
    flujo.add_edge(
        "coordinador",
        "pedidos"
    )

    flujo.add_conditional_edges(
        "pedidos",
        verificar_pedido,
        {
            "inventario": "inventario",
            END: END
        }
    )

    flujo.add_conditional_edges(
        "inventario",
        verificar_inventario_disponible,
        {
            "recursos": "recursos",
            END: END
        }
    )

    flujo.add_conditional_edges(
        "recursos",
        verificar_recursos_disponibles,
        {
            "despacho": "despacho",
            END: END
        }
    )

    flujo.add_edge(
        "despacho",
        END
    )

    return flujo.compile()


# ==========================================
# EJECUCIÓN DEL FLUJO
# ==========================================

app_flujo = crear_flujo()


def ejecutar_operacion(codigo, productos):

    resultado = app_flujo.invoke({

        "codigo": codigo,
        "productos": productos,
        "actividad_agentes": [],
        "resultado": {}

    })

    return resultado.get(
        "resultado",
        {
            "exitoso": False,
            "mensaje": "La operación no generó un resultado."
        }
    )
