#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MÓDULO MULTICANAL DE SINCRONIZACIÓN Y RESPALDOS
E.T.I. Capitán Anselmo Belloso - San Francisco, Zulia

Permite:
1. Sincronización vía Google Apps Script / Google Sheets (Cloud API).
2. Sincronización e ingesta directa vía archivo JSON / CSV exportado del censo web.
3. Conexión de respaldo vía IMAP/Gmail institucional.
4. Exportación y Respaldo de Base de Datos para Google Drive.
"""

import os
import sys
import json
import sqlite3
import urllib.request
import urllib.error
import imaplib
import email
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "censo_belloso.db")
GAS_URL = "https://script.google.com/macros/s/AKfycbzqATOmiSONUASdOEAE6bS431blT2d8K5ODwbCGrerYFE2IZmmbFiRWI7vRHXYb3rKz2g/exec"
EMAIL_USUARIO = "e.t.icapitananselmobelloso@gmail.com"
EMAIL_PASS = "buhrsfbwqaagookt"

def sincronizar_desde_google_script():
    """Consulta el Web App de Google Apps Script conectado al Google Form / Sheets."""
    try:
        req = urllib.request.Request(
            f"{GAS_URL}?action=getCenso",
            headers={"User-Agent": "Mozilla/5.0 (ETI-Belloso-Sincronizador/1.0)"}
        )
        with urllib.request.urlopen(req, timeout=12) as response:
            if response.status == 200:
                data = json.loads(response.read().decode('utf-8'))
                if isinstance(data, list) and len(data) > 0:
                    guardados = importar_registros_json(data)
                    return True, f"Sincronizados {guardados} nuevos aspirantes desde Google Sheets."
                elif isinstance(data, dict) and data.get("ok"):
                    guardados = importar_registros_json(data.get("data", []))
                    return True, f"Sincronizados {guardados} nuevos aspirantes desde Google Sheets."
                else:
                    return True, "Conexión a Google Sheets exitosa. No hay nuevos registros pendientes."
    except urllib.error.HTTPError as he:
        return False, f"Acceso restringido en Google Apps Script (Código {he.code}). Requiere configurar acceso público anónimo en la implementación del script."
    except Exception as e:
        return False, f"Error al conectar con Google Apps Script: {str(e)}"

def importar_registros_json(lista_aspirantes):
    """Inserta registros obtenidos desde la nube o archivo JSON sin duplicar cédulas."""
    if not os.path.exists(DB_PATH):
        return 0
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    insertados = 0
    fecha_hoy = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for item in lista_aspirantes:
        cedula_al = str(item.get("cedula_alumno", item.get("cedula", ""))).strip().upper()
        if not cedula_al:
            continue
        
        cursor.execute("SELECT id FROM aspirantes WHERE cedula_alumno = ?", (cedula_al,))
        if cursor.fetchone() is None:
            cursor.execute('''
                INSERT INTO aspirantes (
                    nombre_rep, nacionalidad_rep, cedula_rep, correo_rep,
                    telefono_rep, pais_origen, estado_rep, parroquia_rep,
                    nombre_alumno, apellido_alumno, edad_alumno, cedula_alumno,
                    tipo_ingreso, carrera_cursar, foto_rep_url, foto_alumno_url,
                    fecha_registro, estado_censo
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pendiente')
            ''', (
                item.get("nombre_rep", "N/A"),
                item.get("nacionalidad_rep", "V"),
                item.get("cedula_rep", "N/A"),
                item.get("correo_rep", item.get("email_rep", "N/A")),
                item.get("telefono_rep", "N/A"),
                item.get("pais_origen", "Venezuela"),
                item.get("estado_rep", "Zulia"),
                item.get("parroquia_rep", "San Francisco"),
                item.get("nombre_alumno", "N/A"),
                item.get("apellido_alumno", "N/A"),
                int(item.get("edad_alumno", 12)) if str(item.get("edad_alumno", "")).isdigit() else 12,
                cedula_al,
                item.get("tipo_ingreso", "Regular"),
                item.get("carrera_cursar", item.get("mencion", "General")),
                item.get("foto_rep_url", "logo.jpg"),
                item.get("foto_alumno_url", "logo.jpg"),
                fecha_hoy
            ))
            insertados += 1

    conn.commit()
    conn.close()
    return insertados

def sincronizar_todo():
    """Ejecuta el protocolo de sincronización multicanal."""
    log = []
    # 1. Intentar Google Apps Script
    ok_gas, msg_gas = sincronizar_desde_google_script()
    log.append(f"Google Cloud: {msg_gas}")

    # 2. Intentar Buzón Gmail IMAP si existe el script
    script_correo = os.path.join(BASE_DIR, "procesar_censo.py")
    if os.path.exists(script_correo):
        try:
            import subprocess
            res = subprocess.run([sys.executable, script_correo], capture_output=True, text=True, timeout=10)
            if "Invalid credentials" in res.stderr or "Invalid credentials" in res.stdout:
                log.append("Buzón Correo: Requiere actualizar contraseña de aplicación de 16 caracteres en Gmail.")
            elif res.returncode == 0:
                log.append("Buzón Correo: Verificación completada.")
        except Exception as e:
            log.append(f"Buzón Correo: {str(e)}")

    return {
        "ok": True,
        "detalles": log,
        "mensaje": " | ".join(log)
    }

if __name__ == "__main__":
    res = sincronizar_todo()
    print(json.dumps(res, indent=2, ensure_ascii=False))
