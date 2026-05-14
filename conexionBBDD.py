import oracledb
import csv
import os
from datetime import datetime

# Ruta del archivo CSV de logs
_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_LOGS = os.path.join(_DIR, "logs.csv")

# =====================================================================
#  CONEXIÓN / DESCONEXIÓN
# =====================================================================

def conectar(usuario, password):
    try:
        conexion = oracledb.connect(
            user = usuario,
            password = password,
            dsn = "oralabos.dsic.upv.es/labora.dsic.upv.es"
        )
        print("Conectado con éxito")
        return conexion
    except Exception as e:
        print("Error al conectar: ", e)
        return None

def desconectar(conexion):
    if conexion:
        conexion.close()
        print("Desconectado con éxito")

# =====================================================================
#  TABLA: log
# =====================================================================

def insertar_log(conexion, instruccion, tipo="Info"):
    try:
        cursor = conexion.cursor()
        sql = "INSERT INTO log(instruccion, tipo) VALUES (:1, :2)"

        cursor.execute(sql, [instruccion, tipo])

        conexion.commit()
        cursor.close()

    except Exception as e:
        print("Error al insertar log:", e)

    # Guardar en CSV
    try:
        archivo_nuevo = not os.path.exists(CSV_LOGS)
        with open(CSV_LOGS, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter=";")
            if archivo_nuevo:
                writer.writerow(["fecha", "tipo", "instruccion"])
            writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), tipo, instruccion])
    except Exception as e:
        print("Error al escribir en CSV:", e)

def obtener_logs(conexion, tipo_filtro=None):
    try:
        cursor = conexion.cursor()
        sql = "SELECT id, fecha, tipo, instruccion FROM log"
        params = []
        
        if tipo_filtro and tipo_filtro != "Todos":
            sql += " WHERE tipo = :1"
            params.append(tipo_filtro)
            
        sql += " ORDER BY id DESC"
        
        print(f"SQL a ejecutar: {sql} con parametros: {params}")
        
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)

        resultados = cursor.fetchall()
        cursor.close()
        return resultados
    except Exception as e:
        print("Error al consultar logs:", e)
        return []

def eliminar_logs(conexion):
    """Elimina todos los registros de la tabla log."""
    try:
        cursor = conexion.cursor()
        cursor.execute("DELETE FROM log")
        conexion.commit()
        cursor.close()
        print("Todos los logs eliminados")
    except Exception as e:
        print("Error al eliminar logs:", e)

# =====================================================================
#  TABLA: Movimiento
# =====================================================================

def insertar_movimiento(conexion, x, y, z, pitch, roll, yaw):
    """Inserta un registro de movimiento con las coordenadas y rotaciones."""
    try:
        cursor = conexion.cursor()
        sql = """INSERT INTO Movimiento(x, y, z, pitch, roll, yaw)
                 VALUES (:1, :2, :3, :4, :5, :6)"""
        cursor.execute(sql, [x, y, z, pitch, roll, yaw])
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("Error al insertar movimiento:", e)

def obtener_movimientos(conexion):
    """Devuelve todos los registros de movimiento ordenados por id descendente."""
    try:
        cursor = conexion.cursor()
        sql = "SELECT id, x, y, z, pitch, roll, yaw FROM Movimiento ORDER BY id DESC"
        cursor.execute(sql)
        resultados = cursor.fetchall()
        cursor.close()
        return resultados
    except Exception as e:
        print("Error al consultar movimientos:", e)
        return []

def obtener_ultimo_movimiento(conexion):
    """Devuelve el último registro de movimiento."""
    try:
        cursor = conexion.cursor()
        sql = """SELECT id, x, y, z, pitch, roll, yaw FROM Movimiento
                 ORDER BY id DESC FETCH FIRST 1 ROWS ONLY"""
        cursor.execute(sql)
        resultado = cursor.fetchone()
        cursor.close()
        return resultado
    except Exception as e:
        print("Error al consultar último movimiento:", e)
        return None

def eliminar_movimientos(conexion):
    """Elimina todos los registros de movimiento."""
    try:
        cursor = conexion.cursor()
        cursor.execute("DELETE FROM Movimiento")
        conexion.commit()
        cursor.close()
        print("Todos los movimientos eliminados")
    except Exception as e:
        print("Error al eliminar movimientos:", e)

# =====================================================================
#  TABLA: Robot
# =====================================================================

def insertar_robot(conexion, nombre, tipo, estado):
    """Inserta un nuevo robot. estado: 1 = activo, 0 = inactivo."""
    try:
        cursor = conexion.cursor()
        sql = """INSERT INTO Robot(Nombre, tipo, estado)
                 VALUES (:1, :2, :3)"""
        cursor.execute(sql, [nombre, tipo, int(estado)])
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("Error al insertar robot:", e)

def obtener_robots(conexion):
    """Devuelve todos los robots registrados."""
    try:
        cursor = conexion.cursor()
        sql = "SELECT id, Nombre, tipo, estado FROM Robot ORDER BY id"
        cursor.execute(sql)
        resultados = cursor.fetchall()
        cursor.close()
        return resultados
    except Exception as e:
        print("Error al consultar robots:", e)
        return []

def obtener_robot_por_id(conexion, robot_id):
    """Devuelve un robot por su id."""
    try:
        cursor = conexion.cursor()
        sql = "SELECT id, Nombre, tipo, estado FROM Robot WHERE id = :1"
        cursor.execute(sql, [robot_id])
        resultado = cursor.fetchone()
        cursor.close()
        return resultado
    except Exception as e:
        print("Error al consultar robot:", e)
        return None

def actualizar_estado_robot(conexion, robot_id, estado):
    """Actualiza el estado de un robot. estado: 1 = activo, 0 = inactivo."""
    try:
        cursor = conexion.cursor()
        sql = "UPDATE Robot SET estado = :1 WHERE id = :2"
        cursor.execute(sql, [int(estado), robot_id])
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("Error al actualizar estado del robot:", e)

def eliminar_robot(conexion, robot_id):
    """Elimina un robot por su id."""
    try:
        cursor = conexion.cursor()
        sql = "DELETE FROM Robot WHERE id = :1"
        cursor.execute(sql, [robot_id])
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("Error al eliminar robot:", e)

# =====================================================================
#  TABLA: Cinta
# =====================================================================

def insertar_cinta(conexion, direccion, velocidad, estado):
    """Inserta un registro de cinta. estado: 1 = activa, 0 = parada."""
    try:
        cursor = conexion.cursor()
        sql = """INSERT INTO Cinta(direccion, velocidad, estado)
                 VALUES (:1, :2, :3)"""
        cursor.execute(sql, [direccion, velocidad, int(estado)])
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("Error al insertar cinta:", e)

def obtener_cintas(conexion):
    """Devuelve todos los registros de cinta."""
    try:
        cursor = conexion.cursor()
        sql = "SELECT id, direccion, velocidad, estado FROM Cinta ORDER BY id"
        cursor.execute(sql)
        resultados = cursor.fetchall()
        cursor.close()
        return resultados
    except Exception as e:
        print("Error al consultar cintas:", e)
        return []

def obtener_cinta_por_id(conexion, cinta_id):
    """Devuelve una cinta por su id."""
    try:
        cursor = conexion.cursor()
        sql = "SELECT id, direccion, velocidad, estado FROM Cinta WHERE id = :1"
        cursor.execute(sql, [cinta_id])
        resultado = cursor.fetchone()
        cursor.close()
        return resultado
    except Exception as e:
        print("Error al consultar cinta:", e)
        return None

def actualizar_cinta(conexion, cinta_id, direccion, velocidad, estado):
    """Actualiza dirección, velocidad y estado de una cinta."""
    try:
        cursor = conexion.cursor()
        sql = """UPDATE Cinta SET direccion = :1, velocidad = :2, estado = :3
                 WHERE id = :4"""
        cursor.execute(sql, [direccion, velocidad, int(estado), cinta_id])
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("Error al actualizar cinta:", e)

def actualizar_estado_cinta(conexion, cinta_id, estado):
    """Actualiza solo el estado de una cinta. estado: 1 = activa, 0 = parada."""
    try:
        cursor = conexion.cursor()
        sql = "UPDATE Cinta SET estado = :1 WHERE id = :2"
        cursor.execute(sql, [int(estado), cinta_id])
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("Error al actualizar estado de cinta:", e)

def eliminar_cinta(conexion, cinta_id):
    """Elimina una cinta por su id."""
    try:
        cursor = conexion.cursor()
        sql = "DELETE FROM Cinta WHERE id = :1"
        cursor.execute(sql, [cinta_id])
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("Error al eliminar cinta:", e)

# =====================================================================
#  TABLA: Sensores
# =====================================================================

def insertar_sensor(conexion, estado):
    """Inserta un nuevo sensor. estado: 1 = activo, 0 = inactivo."""
    try:
        cursor = conexion.cursor()
        sql = "INSERT INTO Sensores(estado) VALUES (:1)"
        cursor.execute(sql, [int(estado)])
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("Error al insertar sensor:", e)

def obtener_sensores(conexion):
    """Devuelve todos los sensores registrados."""
    try:
        cursor = conexion.cursor()
        sql = "SELECT id, estado FROM Sensores ORDER BY id"
        cursor.execute(sql)
        resultados = cursor.fetchall()
        cursor.close()
        return resultados
    except Exception as e:
        print("Error al consultar sensores:", e)
        return []

def obtener_sensor_por_id(conexion, sensor_id):
    """Devuelve un sensor por su id."""
    try:
        cursor = conexion.cursor()
        sql = "SELECT id, estado FROM Sensores WHERE id = :1"
        cursor.execute(sql, [sensor_id])
        resultado = cursor.fetchone()
        cursor.close()
        return resultado
    except Exception as e:
        print("Error al consultar sensor:", e)
        return None

def actualizar_estado_sensor(conexion, sensor_id, estado):
    """Actualiza el estado de un sensor. estado: 1 = activo, 0 = inactivo."""
    try:
        cursor = conexion.cursor()
        sql = "UPDATE Sensores SET estado = :1 WHERE id = :2"
        cursor.execute(sql, [int(estado), sensor_id])
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("Error al actualizar estado del sensor:", e)

def eliminar_sensor(conexion, sensor_id):
    """Elimina un sensor por su id."""
    try:
        cursor = conexion.cursor()
        sql = "DELETE FROM Sensores WHERE id = :1"
        cursor.execute(sql, [sensor_id])
        conexion.commit()
        cursor.close()
    except Exception as e:
        print("Error al eliminar sensor:", e)
