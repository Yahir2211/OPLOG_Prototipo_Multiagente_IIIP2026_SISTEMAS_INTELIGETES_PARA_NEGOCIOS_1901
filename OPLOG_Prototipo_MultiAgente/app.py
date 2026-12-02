
import streamlit as st

from database import (
    inicializar_db,
    obtener_productos,
    obtener_pedidos
)

from workflow import ejecutar_operacion
from llm_service import generar_explicacion


# ==========================================
# CONFIGURACIÓN
# ==========================================

st.set_page_config(
    page_title="OPLOG | Gestión Logística Inteligente",
    page_icon="📦",
    layout="wide"
)

inicializar_db()


# ==========================================
# ESTILOS VISUALES
# ==========================================

st.markdown("""
<style>

.main {
    background-color: #f5f7fb;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.encabezado {
    background: linear-gradient(120deg, #102a43, #176b87);
    padding: 28px;
    border-radius: 14px;
    color: white;
    margin-bottom: 25px;
}

.encabezado h1 {
    color: white;
    margin-bottom: 5px;
}

.encabezado p {
    color: #d9eaf2;
    font-size: 16px;
}

.subtitulo {
    color: #176b87;
    font-weight: 700;
    font-size: 20px;
    margin-top: 10px;
}

div[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #e1e8ef;
    padding: 18px;
    border-radius: 12px;
}

div[data-testid="stForm"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e1e8ef;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# ENCABEZADO PRINCIPAL
# ==========================================

st.markdown("""
<div class="encabezado">
    <h1>📦 OPLOG</h1>
    <p>Sistema Inteligente de Gestión de Operaciones Logísticas</p>
    <p>Simulación académica mediante coordinación de cinco agentes inteligentes.</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# DATOS GENERALES
# ==========================================

productos_db = obtener_productos()
pedidos = obtener_pedidos()

despachados = sum(
    1 for pedido in pedidos
    if pedido["estado"] == "Despachado"
)

pendientes = sum(
    1 for pedido in pedidos
    if pedido["estado"] == "Pendiente"
)


# ==========================================
# INDICADORES
# ==========================================

st.markdown(
    '<div class="subtitulo">📊 Resumen de operaciones</div>',
    unsafe_allow_html=True
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Agentes inteligentes", "5")

with col2:
    st.metric("Productos registrados", len(productos_db))

with col3:
    st.metric("Pedidos registrados", len(pedidos))

with col4:
    st.metric("Pedidos despachados", despachados)


st.divider()


# ==========================================
# PESTAÑAS PRINCIPALES
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📋 Procesar pedidos",
    "🤖 Agentes inteligentes",
    "📦 Inventario",
    "📝 Historial"
])


# ==========================================
# PESTAÑA 1: PROCESAMIENTO
# ==========================================

with tab1:

    st.header("Registro de pedidos")

    st.write(
        "Registra los productos solicitados para iniciar "
        "el procesamiento automático de la operación."
    )

    with st.form("formulario_pedido"):

        codigo = st.text_input(
            "Código del pedido",
            placeholder="Ejemplo: P010"
        )

        st.subheader("Productos solicitados")

        col1, col2, col3 = st.columns(3)

        with col1:
            camisetas = st.number_input(
                "Camisetas",
                min_value=0,
                step=1
            )

        with col2:
            zapatos = st.number_input(
                "Zapatos",
                min_value=0,
                step=1
            )

        with col3:
            mochilas = st.number_input(
                "Mochilas",
                min_value=0,
                step=1
            )

        enviar = st.form_submit_button(
            "🚀 Procesar operación",
            use_container_width=True
        )

    if enviar:

        productos = {}

        if camisetas > 0:
            productos["Camisetas"] = int(camisetas)

        if zapatos > 0:
            productos["Zapatos"] = int(zapatos)

        if mochilas > 0:
            productos["Mochilas"] = int(mochilas)

        if not codigo.strip():

            st.error("Debes ingresar el código del pedido.")

        elif not productos:

            st.error("Debes seleccionar al menos un producto.")

        else:

            with st.spinner(
                "Los agentes están coordinando la operación..."
            ):

                try:

                    resultado = ejecutar_operacion(
                        codigo,
                        productos
                    )

                    st.session_state["ultimo_resultado"] = resultado

                    with st.spinner(
                        "La inteligencia artificial está analizando la operación..."
                    ):

                        explicacion = generar_explicacion(resultado)

                    st.session_state["ultimo_analisis"] = explicacion

                except Exception as error:

                    st.error(
                        f"Error durante el procesamiento: {error}"
                    )

    # RESULTADOS DE LA OPERACIÓN

    if "ultimo_resultado" in st.session_state:

        resultado = st.session_state["ultimo_resultado"]

        st.divider()
        st.subheader("Resultado de la operación")

        if resultado.get("exitoso"):

            st.success(resultado["mensaje"])

        else:

            st.error(
                resultado.get(
                    "mensaje",
                    "La operación no pudo completarse."
                )
            )

        st.write("**Información del pedido**")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Código",
                resultado.get("codigo", "No disponible")
            )

        with col2:
            st.metric(
                "Prioridad",
                resultado.get("prioridad", "No determinada")
            )

        with st.expander(
            "Ver información técnica completa",
            expanded=False
        ):
            st.json(resultado)


# ==========================================
# PESTAÑA 2: AGENTES INTELIGENTES
# ==========================================

with tab2:

    st.header("Centro de coordinación de agentes")

    st.write(
        "Los cinco agentes colaboran para validar, "
        "evaluar y ejecutar las operaciones logísticas."
    )

    agentes = [
        (
            "🎯 Agente Coordinador",
            "Supervisa el flujo de trabajo y coordina las decisiones."
        ),
        (
            "📋 Agente de Pedidos",
            "Valida los pedidos y establece su prioridad."
        ),
        (
            "📦 Agente de Inventario",
            "Comprueba las existencias de los productos."
        ),
        (
            "👷 Agente de Recursos",
            "Asigna trabajadores y robots disponibles."
        ),
        (
            "🚚 Agente de Despacho",
            "Ejecuta el despacho y actualiza la operación."
        )
    ]

    columnas = st.columns(2)

    for i, (nombre, funcion) in enumerate(agentes):

        with columnas[i % 2]:

            with st.container(border=True):

                st.subheader(nombre)
                st.write(funcion)

    st.divider()

    st.subheader("Registro de actividad")

    if "ultimo_resultado" in st.session_state:

        actividad = st.session_state[
            "ultimo_resultado"
        ].get("actividad_agentes", [])

        if actividad:

            for numero, accion in enumerate(
                actividad,
                start=1
            ):

                with st.expander(
                    f"{numero}. {accion['agente']} | {accion['estado']}",
                    expanded=False
                ):

                    st.write("**Acción realizada:**")
                    st.write(accion["accion"])

                    if "detalles" in accion:

                        st.write("**Detalle de inventario:**")

                        st.dataframe(
                            accion["detalles"],
                            use_container_width=True,
                            hide_index=True
                        )

        else:

            st.info(
                "No se registraron actividades para esta operación."
            )

    else:

        st.info(
            "Procesa un pedido para visualizar la actividad de los agentes."
        )

    st.divider()

    st.subheader("Análisis de inteligencia artificial")

    if "ultimo_analisis" in st.session_state:

        st.write(st.session_state["ultimo_analisis"])

    else:

        st.info(
            "El análisis de Llama 3.2 aparecerá después de procesar un pedido."
        )


# ==========================================
# PESTAÑA 3: INVENTARIO
# ==========================================

with tab3:

    st.header("Control de inventario")

    st.write(
        "Consulta las existencias actuales de los productos registrados."
    )

    productos_db = obtener_productos()

    if productos_db:

        st.dataframe(
            [
                {
                    "Producto": producto["nombre"],
                    "Existencias disponibles": producto["stock"]
                }
                for producto in productos_db
            ],
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Existencias por producto")

        columnas = st.columns(3)

        for i, producto in enumerate(productos_db):

            with columnas[i % 3]:

                st.metric(
                    producto["nombre"],
                    producto["stock"]
                )

    else:

        st.info("No hay productos registrados.")


# ==========================================
# PESTAÑA 4: HISTORIAL
# ==========================================

with tab4:

    st.header("Historial de operaciones")

    pedidos = obtener_pedidos()

    if pedidos:

        st.dataframe(
            [
                {
                    "Código": pedido["codigo"],
                    "Estado": pedido["estado"],
                    "Prioridad": pedido["prioridad"]
                }
                for pedido in pedidos
            ],
            use_container_width=True,
            hide_index=True
        )

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Pedidos pendientes", pendientes)

        with col2:
            st.metric("Pedidos despachados", despachados)

    else:

        st.info("Todavía no hay pedidos registrados.")


# ==========================================
# PIE DE PÁGINA: INFORMACIÓN DEL EQUIPO
# ==========================================

st.divider()

st.markdown(
    "<h2 style='text-align:center; color:#176b87;'>📦 OPLOG</h2>",
    unsafe_allow_html=True
)

st.markdown(
    "<h4 style='text-align:center;'>Sistemas Inteligentes para Negocios 1901</h4>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;'>Agentes Autónomos de IA y Orquestación Multi-Agente</p>",
    unsafe_allow_html=True
)

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Información del equipo")
    st.write("**Nombre del equipo:** Equipo #1")
    st.write(
        "**Tema seleccionado:** 1. Agentes Autónomos de IA "
        "y Orquestación Multi-Agente"
    )

    st.subheader("Coordinador")
    st.write("**Nombre:** YAHIR ANTONIO CLAROS SANCHEZ")
    st.write("**Número de cuenta:** 1012200400054")

with col2:
    st.subheader("Integrantes")

    st.write("**1. EDWIN JAVIER VILLATORO BARRALAGA**")
    st.write("0201199600072")

    st.write("**2. ELDA ISABEL PERDOMO MURILLO**")
    st.write("1007200400085")

    st.write("**3. JOSE MANUEL ACOSTA GARCIA**")
    st.write("1401200500283")

    st.write("**4. NOHELIA PATRICIA HERNANDEZ RIVAS**")
    st.write("0805200500402")

    st.write("**5. YAHIR ANTONIO CLAROS SANCHEZ**")
    st.write("1012200400054")

st.divider()

st.caption(
    "OPLOG | Prototipo académico de operaciones logísticas "
    "con inteligencia artificial."
)
