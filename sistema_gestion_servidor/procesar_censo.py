import imaplib
import email
import sqlite3
import re
import os
import smtplib
import hashlib
from datetime import datetime, timedelta
from email.message import EmailMessage
from bs4 import BeautifulSoup

# --- CONFIGURACIÓN INSTITUCIONAL ---
EMAIL_USUARIO = "e.t.icapitananselmobelloso@gmail.com"
EMAIL_PASS = "buhrsfbwqaagookt"  # Clave de aplicación Gmail institucional
ETIQUETA_GMAIL = "Nuevo Registro de Censo ETI"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "censo_belloso.db")
CARPETA_ADJUNTOS = os.path.join(BASE_DIR, "adjuntos_censo")
CARPETA_REP = os.path.join(BASE_DIR, "adjuntos_censo_representante")

for d in [CARPETA_ADJUNTOS, CARPETA_REP]:
    if not os.path.exists(d):
        os.makedirs(d, exist_ok=True)

def guardar_foto_unica(nombre_prefijo, contenido):
    """Calcula hash para evitar fotos duplicadas en disco."""
    file_hash = hashlib.md5(contenido).hexdigest()
    nombre_archivo = f"{nombre_prefijo}_{file_hash[:8]}.jpg"
    carpeta = CARPETA_REP if nombre_prefijo.startswith("rep") else CARPETA_ADJUNTOS
    ruta = os.path.join(carpeta, nombre_archivo)
    if not os.path.exists(ruta):
        with open(ruta, 'wb') as f:
            f.write(contenido)
    return os.path.relpath(ruta, BASE_DIR)

def enviar_aviso_duplicado(destinatario, nombre_rep, nombre_alum):
    """Envía un correo informando que el aspirante ya posee un registro previo."""
    if not destinatario or destinatario == "N/A" or "@" not in destinatario:
        return False
    try:
        msg = EmailMessage()
        msg['Subject'] = "Aviso Institucional: Registro Existente en Censo ETI Belloso"
        msg['From'] = f"E.T.I. Capitán Anselmo Belloso <{EMAIL_USUARIO}>"
        msg['To'] = destinatario

        cuerpo_texto = (
            f"Estimado(a) {nombre_rep},\n\n"
            f"Le informamos que en la base de datos institucional de la Escuela Técnica Industrial "
            f"Capitán Anselmo Belloso ya consta un registro previo para el aspirante: {nombre_alum}.\n\n"
            f"Si ya completó su censo, su postulación se encuentra en proceso de revisión por parte "
            f"del Comité de Admisión y Control de Estudio.\n\n"
            f"Para cualquier rectificación, puede acudir a nuestra sede en horario de atención (7:30 AM a 1:00 PM).\n\n"
            f"Atentamente,\n"
            f"Departamento de Control de Estudio\n"
            f"E.T.I. Capitán Anselmo Belloso - San Francisco, Zulia"
        )
        msg.set_content(cuerpo_texto)

        with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=15) as smtp:
            smtp.login(EMAIL_USUARIO, EMAIL_PASS)
            smtp.send_message(msg)
        print(f"📧 Aviso de duplicado enviado a {destinatario} ({nombre_alum})")
        return True
    except Exception as e:
        print(f"❌ Error al enviar correo de duplicado: {e}")
        return False

def enviar_citacion_inscripcion(destinatario, nombre_rep, nombre_alum, carrera, fecha_cita, hora_cita, observaciones=""):
    """
    Envía la notificación formal y citación oficial de inscripción al representante
    cuando el aspirante ha sido evaluado y APROBADO en el censo.
    """
    if not destinatario or destinatario == "N/A" or "@" not in destinatario:
        print(f"⚠️ Correo inválido para citación: {destinatario}")
        return False, "Correo electrónico no válido o ausente."

    try:
        msg = EmailMessage()
        msg['Subject'] = f"🎉 ADMITIDO - Citación Formal de Inscripción | E.T.I. Capitán Anselmo Belloso"
        msg['From'] = f"Control de Estudio E.T.I. Belloso <{EMAIL_USUARIO}>"
        msg['To'] = destinatario

        obs_texto = f"\nObservación del Comité: {observaciones}\n" if observaciones else ""

        cuerpo_texto = (
            f"REPÚBLICA BOLIVARIANA DE VENEZUELA\n"
            f"MINISTERIO DEL PODER POPULAR PARA LA EDUCACIÓN\n"
            f"ESCUELA TÉCNICA INDUSTRIAL ROBINSONIANA CAPITÁN ANSELMO BELLOSO\n"
            f"SAN FRANCISCO - ESTADO ZULIA\n\n"
            f"NOTIFICACIÓN OFICIAL DE ASIGNACIÓN DE CUPO Y CITACIÓN PARA INSCRIPCIÓN\n\n"
            f"Estimado(a) Representante Legal: {nombre_rep}\n\n"
            f"Nos complace informarle que la solicitud de censo para su representado(a):\n"
            f"Aspirante: {nombre_alum}\n"
            f"Especialidad / Mención Técnica Asignada: {carrera}\n"
            f"HA SIDO APROBADA satisfactoriamente por el Comité de Admisión de nuestra institución.\n\n"
            f"Para formalizar la inscripción definitiva y apertura del expediente académico, "
            f"deberá comparecer ante el Departamento de Control de Estudio en la siguiente fecha:\n\n"
            f"📅 FECHA DE LA CITA: {fecha_cita}\n"
            f"⏰ HORA: {hora_cita}\n"
            f"📍 LUGAR: Escuela Técnica Industrial Capitán Anselmo Belloso (Av. Principal, San Francisco)\n"
            f"{obs_texto}\n"
            f"RECAUDOS FÍSICOS OBLIGATORIOS A CONSIGNAR:\n"
            f"1. Copia legible de la Cédula de Identidad del representante y del estudiante.\n"
            f"2. Original y copia de la Partida de Nacimiento del estudiante.\n"
            f"3. Dos (2) fotografías tipo carnet actualizadas del estudiante (fondo blanco).\n"
            f"4. Original de las Notas Certificadas y Constancia de Promoción o Egreso.\n"
            f"5. Copia de la tarjeta de vacunación actualizada.\n"
            f"6. Una (1) carpeta de manila tamaño oficio con gancho número 22.\n\n"
            f"Por favor sea puntual. En caso de no poder asistir en la fecha pautada, comuníquese "
            f"a la brevedad al correo institucional.\n\n"
            f"Atentamente,\n"
            f"Prof. Dirección General y Jefatura de Control de Estudio\n"
            f"E.T.I. Capitán Anselmo Belloso\n"
            f"'Educar para el trabajo digno y liberador'"
        )

        cuerpo_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; background-color: #f8fafc; color: #1e293b; margin: 0; padding: 20px; }}
                .container {{ max-width: 650px; margin: 0 auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.08); border: 1px solid #e2e8f0; }}
                .header {{ background: linear-gradient(135deg, #0b2545 0%, #134074 100%); color: white; padding: 25px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 20px; font-weight: 800; }}
                .header p {{ margin: 5px 0 0; color: #f59e0b; font-size: 13px; font-weight: bold; text-transform: uppercase; }}
                .badge-admitido {{ background: #059669; color: white; padding: 6px 14px; border-radius: 20px; font-weight: bold; display: inline-block; margin-top: 10px; font-size: 13px; }}
                .body {{ padding: 30px; }}
                .cita-box {{ background: #eff6ff; border: 2px dashed #3b82f6; border-radius: 8px; padding: 20px; margin: 20px 0; text-align: center; }}
                .cita-box h2 {{ margin: 0; color: #1d4ed8; font-size: 18px; }}
                .cita-box p {{ margin: 5px 0; font-size: 16px; font-weight: bold; color: #0f172a; }}
                .recaudos-list {{ background: #f8fafc; padding: 20px; border-radius: 8px; border-left: 4px solid #d97706; margin: 20px 0; }}
                .recaudos-list h3 {{ margin-top: 0; color: #0b2545; font-size: 15px; }}
                .recaudos-list ul {{ padding-left: 20px; margin: 0; font-size: 13.5px; line-height: 1.7; }}
                .footer {{ background: #0f172a; color: #94a3b8; padding: 20px; text-align: center; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>E.T.I. CAPITÁN ANSELMO BELLOSO</h1>
                    <p>Departamento de Control de Estudio y Admisión</p>
                    <div class="badge-admitido">✅ POSTULACIÓN APROBADA</div>
                </div>
                <div class="body">
                    <p>Estimado(a) Representante Legal <strong>{nombre_rep}</strong>,</p>
                    <p>Nos complace informarle que la solicitud de censo para su representado(a) <strong>{nombre_alum}</strong> ha sido evaluada y <strong>APROBADA</strong> para ingresar a:</p>
                    <p style="font-size: 16px; color: #0b2545; font-weight: bold; background: #fef3c7; padding: 10px; border-radius: 6px; text-align: center;">
                        🛠️ {carrera}
                    </p>
                    <p>Para formalizar la inscripción definitiva y emisión de su <strong>Carnet Estudiantil Oficial</strong>, debe acudir a nuestra sede institucional:</p>
                    
                    <div class="cita-box">
                        <h2>CITACIÓN OFICIAL DE INSCRIPCIÓN</h2>
                        <p>📅 Fecha: {fecha_cita}</p>
                        <p>⏰ Horario: {hora_cita}</p>
                        <p style="font-size: 13px; color: #64748b; font-weight: normal; margin-top: 8px;">Lugar: Unidad Educativa ETI Anselmo Belloso - San Francisco</p>
                    </div>

                    <div class="recaudos-list">
                        <h3>📋 Recaudos Físicos Obligatorios a Consignar:</h3>
                        <ul>
                            <li>Copia legible de Cédula de Identidad de Representante y Alumno.</li>
                            <li>Original y copia de la Partida de Nacimiento.</li>
                            <li>Dos (2) fotos tipo carnet recientes con uniforme.</li>
                            <li>Notas certificadas y constancia de promoción oficial.</li>
                            <li>Copia de cartón de vacunas actualizado.</li>
                            <li>Una (1) carpeta manila oficio con gancho.</li>
                        </ul>
                    </div>

                    <p style="font-size: 13px; color: #64748b;">
                        <em>Por favor ser puntual para garantizar la asignación expedita de sección y horario técnico.</em>
                    </p>
                </div>
                <div class="footer">
                    Escuela Técnica Industrial Capitán Anselmo Belloso • San Francisco, Zulia<br>
                    Correo: e.t.icapitananselmobelloso@gmail.com
                </div>
            </div>
        </body>
        </html>
        """

        msg.set_content(cuerpo_texto)
        msg.add_alternative(cuerpo_html, subtype='html')

        with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=20) as smtp:
            smtp.login(EMAIL_USUARIO, EMAIL_PASS)
            smtp.send_message(msg)

        print(f"✅ Citación de inscripción enviada exitosamente a: {destinatario} para {nombre_alum}")
        return True, "Citación enviada correctamente."
    except Exception as e:
        err_msg = f"Error al enviar citación por correo: {str(e)}"
        print(f"❌ {err_msg}")
        return False, err_msg

def aprobar_aspirante_y_notificar(aspirante_id, fecha_cita=None, hora_cita="08:30 AM", observacion=""):
    """
    Función integral que aprueba al aspirante en la base de datos y envía el correo formal.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT id, nombre_rep, correo_rep, nombre_alumno, apellido_alumno, cedula_alumno, carrera_cursar, estado_censo
        FROM aspirantes WHERE id = ?
    ''', (aspirante_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return False, "Aspirante no encontrado."

    aid, nom_rep, email_rep, nom_al, ape_al, ci_al, carrera, estado = row
    nom_alum_full = f"{nom_al} {ape_al}".strip()

    if not fecha_cita:
        # Pauta por defecto 3 días hábiles en adelante
        fecha_cita = (datetime.now() + timedelta(days=3)).strftime("%d/%m/%Y")

    fecha_aprob = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Intentar enviar el correo
    enviado, mensaje_envio = enviar_citacion_inscripcion(
        destinatario=email_rep,
        nombre_rep=nom_rep,
        nombre_alum=nom_alum_full,
        carrera=carrera,
        fecha_cita=fecha_cita,
        hora_cita=hora_cita,
        observaciones=observacion
    )

    # Actualizar estado en la base de datos
    cursor.execute('''
        UPDATE aspirantes
        SET estado_censo = 'Aprobado',
            fecha_aprobacion = ?,
            fecha_cita_inscripcion = ?,
            hora_cita = ?,
            observacion_comite = ?,
            notificacion_enviada = ?
        WHERE id = ?
    ''', (fecha_aprob, fecha_cita, hora_cita, observacion, 1 if enviado else 0, aspirante_id))

    # Registrar en auditoría
    cursor.execute('''
        INSERT INTO auditoria (usuario, accion, modulo, detalle, fecha)
        VALUES ('CONTROL_ESTUDIO', 'APROBAR_CENSO', 'CENSO', ?, ?)
    ''', (f"Aspirante ID {aspirante_id} ({nom_alum_full}) aprobado para {carrera}. Cita: {fecha_cita} {hora_cita}. Correo: {'Enviado' if enviado else 'Fallo'}", fecha_aprob))

    conn.commit()
    conn.close()

    if enviado:
        return True, f"Aspirante aprobado con éxito y citación enviada a {email_rep}."
    else:
        return True, f"Aspirante aprobado en el sistema, pero el correo no pudo enviarse: {mensaje_envio}"

def procesar():
    """
    Sincroniza los correos de Gmail (vía IMAP) recibidos del formulario de censo.
    """
    print("🚀 Iniciando sincronización de censo vía correo electrónico...")
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com", timeout=20)
        mail.login(EMAIL_USUARIO, EMAIL_PASS)
        
        # Intentar seleccionar la etiqueta del censo o INBOX como fallback
        res, _ = mail.select(f'"{ETIQUETA_GMAIL}"')
        if res != 'OK':
            res, _ = mail.select("INBOX")
        
        # Buscar correos con el asunto del censo o todos en la carpeta
        _, msgs = mail.search(None, '(SUBJECT "Nuevo Registro de Censo ETI")')
        ids_correos = msgs[0].split()
        if not ids_correos:
            _, msgs = mail.search(None, 'ALL')
            ids_correos = msgs[0].split()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        campos = [
            "nombre_rep", "nacionalidad_rep", "cedula_rep", "email_rep", "telefono_rep", 
            "pais_origen", "estado_rep", "parroquia_rep", "direccion_rep", "nombre_alumno", 
            "apellido_alumno", "edad_alumno", "cedula_alumno", "tipo_ingreso", "carrera_cursar"
        ]

        nuevos_guardados = 0

        for e_id in ids_correos:
            try:
                _, data = mail.fetch(e_id, "(RFC822)")
                msg = email.message_from_bytes(data[0][1])

                texto_raw = ""
                for part in msg.walk():
                    ctype = part.get_content_type()
                    if ctype == "text/plain":
                        texto_raw += "\n" + part.get_payload(decode=True).decode('utf-8', 'ignore')
                    elif ctype == "text/html":
                        html_content = part.get_payload(decode=True).decode('utf-8', 'ignore')
                        soup = BeautifulSoup(html_content, 'html.parser')
                        texto_raw += "\n" + soup.get_text(separator='\n')

                def extraer(etiqueta):
                    pattern = rf"{re.escape(etiqueta)}(.*?)(?={'|'.join([re.escape(c) for c in campos])}|$)"
                    match = re.search(pattern, texto_raw, re.IGNORECASE | re.DOTALL)
                    if match:
                        val = match.group(1).strip(" :\n\r\t")
                        # Limpiar delimitadores si los hay
                        val = val.split("\n")[0].strip()
                        return val if val else "N/A"
                    return "N/A"

                cedula_al = extraer("cedula_alumno")
                if cedula_al == "N/A" or not cedula_al:
                    continue

                nombre_rep = extraer("nombre_rep")
                nombre_al = extraer("nombre_alumno")
                apellido_al = extraer("apellido_alumno")
                email_rep = extraer("email_rep")
                carrera = extraer("carrera_cursar")
                nombre_alum_full = f"{nombre_al} {apellido_al}".strip()

                cursor.execute("SELECT 1 FROM aspirantes WHERE cedula_alumno = ?", (cedula_al,))
                if cursor.fetchone() is None:
                    # Guardar adjuntos
                    ruta_rep, ruta_alum = "logo.jpg", "logo.jpg"
                    for part in msg.walk():
                        if part.get_content_type().startswith("image/"):
                            contenido = part.get_payload(decode=True)
                            nombre_adj = (part.get_filename() or "").lower()
                            if "rep" in nombre_adj:
                                ruta_rep = guardar_foto_unica("rep", contenido)
                            else:
                                ruta_alum = guardar_foto_unica("alum", contenido)

                    fecha_ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    cursor.execute('''
                        INSERT INTO aspirantes (
                            nombre_rep, nacionalidad_rep, cedula_rep, correo_rep, 
                            telefono_rep, pais_origen, estado_rep, parroquia_rep, 
                            nombre_alumno, apellido_alumno, edad_alumno, cedula_alumno, 
                            tipo_ingreso, carrera_cursar, foto_rep_url, foto_alumno_url, 
                            fecha_registro, estado_censo
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pendiente')
                    ''', (
                        nombre_rep, extraer("nacionalidad_rep"), extraer("cedula_rep"), email_rep,
                        extraer("telefono_rep"), extraer("pais_origen"), extraer("estado_rep"), extraer("parroquia_rep"),
                        nombre_al, apellido_al, int(extraer("edad_alumno")) if extraer("edad_alumno").isdigit() else 12,
                        cedula_al, extraer("tipo_ingreso"), carrera, ruta_rep, ruta_alum, fecha_ahora
                    ))
                    conn.commit()
                    nuevos_guardados += 1
                    print(f"✅ Nuevo aspirante guardado: {nombre_alum_full} ({carrera})")
                else:
                    enviar_aviso_duplicado(email_rep, nombre_rep, nombre_alum_full)

            except Exception as e:
                print(f"❌ Error al procesar correo ID {e_id}: {e}")

        conn.close()
        mail.logout()
        print(f"🏁 Sincronización finalizada. Nuevos aspirantes agregados: {nuevos_guardados}")
        return True, f"Sincronización completada. Nuevos registros: {nuevos_guardados}"

    except Exception as e:
        err = f"No se pudo conectar al servidor de correo: {str(e)}"
        print(f"⚠️ {err}")
        return False, err

if __name__ == "__main__":
    procesar()
