
import sqlite3

DB_NAME = "oplog.db"


def conectar():
    conexion = sqlite3.connect(DB_NAME)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def inicializar_db():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            estado TEXT NOT NULL DEFAULT 'Pendiente',
            prioridad TEXT NOT NULL DEFAULT 'Normal'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS detalle_pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            producto_id INTEGER NOT NULL,
            cantidad INTEGER NOT NULL,
            FOREIGN KEY (pedido_id) REFERENCES pedidos(id),
            FOREIGN KEY (producto_id) REFERENCES productos(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trabajadores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            disponible INTEGER NOT NULL DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS robots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            disponible INTEGER NOT NULL DEFAULT 1
        )
    """)

    conexion.commit()
    conexion.close()

    cargar_datos_iniciales()


def cargar_datos_iniciales():
    conexion = conectar()
    cursor = conexion.cursor()

    productos = [
        ("Camisetas", 20),
        ("Zapatos", 10),
        ("Mochilas", 5)
    ]

    trabajadores = [
        ("Trabajador 1", 1),
        ("Trabajador 2", 1)
    ]

    robots = [
        ("Robot 1", 1),
        ("Robot 2", 1)
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO productos (nombre, stock)
        VALUES (?, ?)
    """, productos)

    cursor.executemany("""
        INSERT OR IGNORE INTO trabajadores (nombre, disponible)
        VALUES (?, ?)
    """, trabajadores)

    cursor.executemany("""
        INSERT OR IGNORE INTO robots (nombre, disponible)
        VALUES (?, ?)
    """, robots)

    conexion.commit()
    conexion.close()


def guardar_pedido(codigo, prioridad, productos):
    conexion = conectar()

    try:
        cursor = conexion.cursor()

        cursor.execute("""
            INSERT INTO pedidos (codigo, estado, prioridad)
            VALUES (?, ?, ?)
        """, (codigo, "Pendiente", prioridad))

        pedido_id = cursor.lastrowid

        for nombre, cantidad in productos.items():
            cursor.execute(
                "SELECT id FROM productos WHERE nombre = ?",
                (nombre,)
            )

            producto = cursor.fetchone()

            if producto is None:
                raise ValueError(f"Producto no registrado: {nombre}")

            cursor.execute("""
                INSERT INTO detalle_pedidos
                (pedido_id, producto_id, cantidad)
                VALUES (?, ?, ?)
            """, (pedido_id, producto["id"], cantidad))

        conexion.commit()
        return True

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()


def despachar_pedido(codigo):
    conexion = conectar()

    try:
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT id, estado
            FROM pedidos
            WHERE codigo = ?
        """, (codigo,))

        pedido = cursor.fetchone()

        if pedido is None:
            raise ValueError("El pedido no existe.")

        if pedido["estado"] != "Pendiente":
            raise ValueError("El pedido no está pendiente.")

        cursor.execute("""
            SELECT dp.producto_id, dp.cantidad, p.nombre, p.stock
            FROM detalle_pedidos dp
            JOIN productos p ON p.id = dp.producto_id
            WHERE dp.pedido_id = ?
        """, (pedido["id"],))

        detalles = cursor.fetchall()

        for detalle in detalles:
            if detalle["stock"] < detalle["cantidad"]:
                raise ValueError(
                    f"Stock insuficiente para {detalle['nombre']}."
                )

        for detalle in detalles:
            cursor.execute("""
                UPDATE productos
                SET stock = stock - ?
                WHERE id = ?
            """, (detalle["cantidad"], detalle["producto_id"]))

        cursor.execute("""
            UPDATE pedidos
            SET estado = 'Despachado'
            WHERE id = ?
        """, (pedido["id"],))

        conexion.commit()

        return {
            "despachado": True,
            "mensaje": "Pedido despachado correctamente."
        }

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()


def obtener_productos():
    conexion = conectar()

    productos = conexion.execute("""
        SELECT nombre, stock
        FROM productos
        ORDER BY nombre
    """).fetchall()

    conexion.close()
    return productos


def obtener_pedidos():
    conexion = conectar()

    pedidos = conexion.execute("""
        SELECT codigo, estado, prioridad
        FROM pedidos
        ORDER BY id DESC
    """).fetchall()

    conexion.close()
    return pedidos
