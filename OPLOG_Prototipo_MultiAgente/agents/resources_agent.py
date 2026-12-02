
from database import conectar


def asignar_recursos():

    conexion = conectar()

    try:
        cursor = conexion.cursor()

        cursor.execute("""
            SELECT id, nombre
            FROM trabajadores
            WHERE disponible = 1
            LIMIT 1
        """)

        trabajador = cursor.fetchone()

        cursor.execute("""
            SELECT id, nombre
            FROM robots
            WHERE disponible = 1
            LIMIT 1
        """)

        robot = cursor.fetchone()

        if trabajador is None or robot is None:
            return {
                "asignado": False,
                "mensaje": "No hay suficientes recursos disponibles."
            }

        cursor.execute("""
            UPDATE trabajadores
            SET disponible = 0
            WHERE id = ?
        """, (trabajador["id"],))

        cursor.execute("""
            UPDATE robots
            SET disponible = 0
            WHERE id = ?
        """, (robot["id"],))

        conexion.commit()

        return {
            "asignado": True,
            "trabajador": trabajador["nombre"],
            "robot": robot["nombre"],
            "mensaje": "Recursos asignados correctamente."
        }

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()


def liberar_recursos():

    conexion = conectar()

    try:
        cursor = conexion.cursor()

        cursor.execute("""
            UPDATE trabajadores
            SET disponible = 1
        """)

        cursor.execute("""
            UPDATE robots
            SET disponible = 1
        """)

        conexion.commit()

        return {
            "mensaje": "Los recursos están disponibles nuevamente."
        }

    finally:
        conexion.close()
