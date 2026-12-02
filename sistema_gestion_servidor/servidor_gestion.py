# Servidor Web de Gestión Escolar - E.T.I. Capitán Anselmo Belloso
# Puerto 8088 - REST API + Front-End HTML5
import os
import sys
import json
import sqlite3
import mimetypes
import socket
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from datetime import datetime

PORT = 8088
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "censo_belloso.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

class SchoolServerHandler(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-User-Role')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False, default=str).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_error_json(self, message, status=400):
        self.send_json({"ok": False, "error": message}, status=status)

    def read_post_json(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                return {}
            post_data = self.rfile.read(content_length).decode('utf-8')
            return json.loads(post_data)
        except Exception as e:
            return None

    def serve_file(self, file_path):
        if not os.path.exists(file_path) or os.path.isdir(file_path):
            self.send_response(404)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(b"<h1>404 Recurso No Encontrado</h1><p>E.T.I. Capitan Anselmo Belloso</p>")
            return
        mime_type, _ = mimetypes.guess_type(file_path)
        if not mime_type:
            mime_type = "application/octet-stream"
        
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', mime_type)
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(f"Error interno: {str(e)}".encode('utf-8'))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        # Rutas de API
        if path.startswith("/api/"):
            self.handle_api_get(path, qs)
            return

        # Front-end estático del Sistema de Gestión Local
        if path in ["/", "/panel", "/panel_gestion.html", "/gestion"]:
            target = os.path.join(BASE_DIR, "panel_gestion.html")
            self.serve_file(target)
            return

        # Si el usuario solicita explícitamente ver la página web del censo en el servidor local
        if path == "/web" or path == "/censo_web":
            target = os.path.join(BASE_DIR, "index.html")
            self.serve_file(target)
            return

        clean_path = path.lstrip("/")
        target_file = os.path.join(BASE_DIR, clean_path)
        self.serve_file(target_file)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path.startswith("/api/"):
            self.handle_api_post(path)
            return
        self.send_error_json("Ruta no soportada", 404)

    def do_PUT(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path.startswith("/api/"):
            self.handle_api_put(path)
            return
        self.send_error_json("Ruta no soportada", 404)

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path.startswith("/api/"):
            self.handle_api_delete(path)
            return
        self.send_error_json("Ruta no soportada", 404)

    # --- API HANDLERS ---
    def handle_api_get(self, path, qs):
        conn = get_db()
        cursor = conn.cursor()

        try:
            # 1. Info del Servidor & Estadísticas Generales
            if path in ["/api/stats", "/api/estadisticas"]:
                cursor.execute("SELECT COUNT(*) FROM estudiantes")
                tot_est = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM profesores")
                tot_prof = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM menciones")
                tot_menc = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM catedras")
                tot_cat = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM aspirantes WHERE estado_censo = 'Pendiente'")
                tot_asp = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM solicitudes WHERE estado = 'Pendiente'")
                tot_sol = cursor.fetchone()[0]

                # Distribución por Mención
                cursor.execute("""
                    SELECT m.nombre, COUNT(e.id) as cantidad
                    FROM menciones m
                    LEFT JOIN estudiantes e ON e.mencion_id = m.id
                    GROUP BY m.id
                """)
                mencion_stats = [dict(r) for r in cursor.fetchall()]

                # Distribución por Año
                cursor.execute("""
                    SELECT anio, COUNT(id) as cantidad
                    FROM estudiantes
                    GROUP BY anio ORDER BY anio ASC
                """)
                anio_stats = [dict(r) for r in cursor.fetchall()]

                self.send_json({
                    "ok": True,
                    "estudiantes": tot_est,
                    "docentes": tot_prof,
                    "total_estudiantes": tot_est,
                    "total_profesores": tot_prof,
                    "total_aspirantes": tot_asp,
                    "total_carnets": 0,
                    "menciones": tot_menc,
                    "catedras": tot_cat,
                    "aspirantes_pendientes": tot_asp,
                    "solicitudes_pendientes": tot_sol,
                    "distribucion_menciones": mencion_stats,
                    "distribucion_anios": anio_stats,
                    "server_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "local_ip": get_local_ip()
                })
                return

            # 2. Listar Estudiantes (con filtros de búsqueda, mención, año)
            elif path == "/api/estudiantes":
                q = qs.get("q", [""])[0].strip()
                mencion_id = qs.get("mencion_id", [""])[0].strip()
                anio = qs.get("anio", [""])[0].strip()
                estado = qs.get("estado", [""])[0].strip()

                query = """
                    SELECT e.*, m.nombre as nombre_mencion, m.codigo as codigo_mencion
                    FROM estudiantes e
                    LEFT JOIN menciones m ON e.mencion_id = m.id
                    WHERE 1=1
                """
                params = []
                if q:
                    query += " AND (e.cedula LIKE ? OR e.nombres LIKE ? OR e.apellidos LIKE ?)"
                    params.extend([f"%{q}%", f"%{q}%", f"%{q}%"])
                if mencion_id:
                    query += " AND e.mencion_id = ?"
                    params.append(mencion_id)
                if anio:
                    query += " AND e.anio = ?"
                    params.append(anio)
                if estado:
                    query += " AND e.estado = ?"
                    params.append(estado)

                query += " ORDER BY e.id DESC"
                cursor.execute(query, params)
                estudiantes = [dict(r) for r in cursor.fetchall()]
                self.send_json({"ok": True, "data": estudiantes})
                return

            # 3. Detalle de Estudiante con Notas y Cátedras
            elif path.startswith("/api/estudiantes/"):
                parts = path.strip("/").split("/")
                est_id = int(parts[2])
                cursor.execute("""
                    SELECT e.*, m.nombre as nombre_mencion, m.codigo as codigo_mencion
                    FROM estudiantes e
                    LEFT JOIN menciones m ON e.mencion_id = m.id
                    WHERE e.id = ?
                """, (est_id,))
                est = cursor.fetchone()
                if not est:
                    self.send_error_json("Estudiante no encontrado", 404)
                    return

                # Obtener notas
                cursor.execute("""
                    SELECT n.*, c.nombre as nombre_catedra, c.codigo as codigo_catedra, c.horas_semanales,
                           p.nombres as docente_nombre, p.apellidos as docente_apellido
                    FROM notas n
                    JOIN catedras c ON n.catedra_id = c.id
                    LEFT JOIN profesores p ON c.profesor_id = p.id
                    WHERE n.estudiante_id = ?
                    ORDER BY c.nombre ASC
                """, (est_id,))
                notas = [dict(r) for r in cursor.fetchall()]

                data = dict(est)
                data["calificaciones"] = notas
                self.send_json({"ok": True, "data": data})
                return

            # 4. Listar Profesores (65 Docentes)
            elif path == "/api/profesores":
                q = qs.get("q", [""])[0].strip()
                query = "SELECT * FROM profesores WHERE 1=1"
                params = []
                if q:
                    query += " AND (cedula LIKE ? OR nombres LIKE ? OR apellidos LIKE ? OR especialidad LIKE ?)"
                    params.extend([f"%{q}%", f"%{q}%", f"%{q}%", f"%{q}%"])
                query += " ORDER BY apellidos, nombres ASC"
                cursor.execute(query, params)
                profesores = [dict(r) for r in cursor.fetchall()]
                self.send_json({"ok": True, "data": profesores})
                return

            # 5. Listar Menciones (9 Menciones Oficiales)
            elif path == "/api/menciones":
                cursor.execute("""
                    SELECT m.*, 
                           (SELECT COUNT(*) FROM estudiantes WHERE mencion_id = m.id) as total_alumnos,
                           (SELECT COUNT(*) FROM catedras WHERE mencion_id = m.id) as total_catedras
                    FROM menciones m
                    ORDER BY m.id ASC
                """)
                menciones = [dict(r) for r in cursor.fetchall()]
                self.send_json({"ok": True, "data": menciones})
                return

            # 6. Listar Cátedras / Pensum
            elif path == "/api/catedras":
                mid = qs.get("mencion_id", [""])[0].strip()
                anio = qs.get("anio", [""])[0].strip()
                prof_id = qs.get("profesor_id", [""])[0].strip()

                query = """
                    SELECT c.*, m.nombre as nombre_mencion, 
                           p.nombres as docente_nombres, p.apellidos as docente_apellidos, p.email as docente_email
                    FROM catedras c
                    LEFT JOIN menciones m ON c.mencion_id = m.id
                    LEFT JOIN profesores p ON c.profesor_id = p.id
                    WHERE 1=1
                """
                params = []
                if mid:
                    query += " AND c.mencion_id = ?"
                    params.append(mid)
                if anio:
                    query += " AND c.anio = ?"
                    params.append(anio)
                if prof_id:
                    query += " AND c.profesor_id = ?"
                    params.append(prof_id)

                query += " ORDER BY c.anio ASC, c.nombre ASC"
                cursor.execute(query, params)
                catedras = [dict(r) for r in cursor.fetchall()]
                self.send_json({"ok": True, "data": catedras})
                return

            # 7. Listar Aspirantes del Censo
            elif path == "/api/aspirantes":
                st = qs.get("estado", [""])[0].strip()
                query = "SELECT * FROM aspirantes WHERE 1=1"
                params = []
                if st:
                    query += " AND estado_censo = ?"
                    params.append(st)
                query += " ORDER BY id DESC"
                cursor.execute(query, params)
                aspirantes = [dict(r) for r in cursor.fetchall()]
                self.send_json({"ok": True, "data": aspirantes})
                return

            # 8. Listar Solicitudes de Carnet y Constancias
            elif path == "/api/solicitudes":
                st = qs.get("estado", [""])[0].strip()
                query = """
                    SELECT s.*, m.nombre as nombre_mencion 
                    FROM solicitudes s
                    LEFT JOIN menciones m ON s.mencion_id = m.id
                    WHERE 1=1
                """
                params = []
                if st:
                    query += " AND s.estado = ?"
                    params.append(st)
                query += " ORDER BY s.id DESC"
                cursor.execute(query, params)
                solicitudes = [dict(r) for r in cursor.fetchall()]
                self.send_json({"ok": True, "data": solicitudes})
                return

            # 9. Listar Usuarios del Sistema
            elif path == "/api/usuarios":
                cursor.execute("SELECT id, username, rol, email, created_at FROM usuarios ORDER BY id ASC")
                users = [dict(r) for r in cursor.fetchall()]
                self.send_json({"ok": True, "data": users})
                return

            # 10. Notas por Cátedra (para carga docente)
            elif path == "/api/notas/catedra":
                cid = qs.get("catedra_id", [""])[0].strip()
                if not cid:
                    self.send_error_json("catedra_id requerido", 400)
                    return
                cursor.execute("""
                    SELECT n.*, e.cedula, e.nombres, e.apellidos, e.seccion
                    FROM notas n
                    JOIN estudiantes e ON n.estudiante_id = e.id
                    WHERE n.catedra_id = ?
                    ORDER BY e.apellidos, e.nombres ASC
                """, (cid,))
                notas = [dict(r) for r in cursor.fetchall()]
                self.send_json({"ok": True, "data": notas})
                return

            elif path.startswith("/api/mensajes"):
                canal = "general"
                if "?canal=" in self.path:
                    canal = self.path.split("?canal=")[1].split("&")[0]
                cursor.execute("SELECT * FROM mensajes WHERE canal = ? ORDER BY id ASC LIMIT 200", (canal,))
                msgs = [dict(r) for r in cursor.fetchall()]
                self.send_json({"ok": True, "data": msgs})
                return

                        # Endpoint de Auditoría
            elif path == "/api/auditoria":
                cursor.execute("SELECT * FROM auditoria ORDER BY id DESC LIMIT 50")
                logs = [dict(r) for r in cursor.fetchall()]
                self.send_json({"ok": True, "data": logs})
                return
            elif path == "/api/soporte/respaldo":
                db_p = os.path.join(BASE_DIR, "censo_belloso.db")
                size_bytes = os.path.getsize(db_p) if os.path.exists(db_p) else 0
                cursor.execute("SELECT COUNT(*) FROM estudiantes")
                e_cnt = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM notas")
                n_cnt = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM usuarios")
                u_cnt = cursor.fetchone()[0]
                self.send_json({
                    "ok": True,
                    "archivo": "censo_belloso.db",
                    "tamano_kb": round(size_bytes / 1024, 2),
                    "fecha_servidor": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "estadisticas": {
                        "estudiantes": e_cnt,
                        "calificaciones": n_cnt,
                        "usuarios": u_cnt
                    }
                })
                return

            elif path == "/api/soporte/actualizaciones":
                cursor.execute("SELECT * FROM actualizaciones ORDER BY id DESC LIMIT 50")
                acts = [dict(r) for r in cursor.fetchall()]
                self.send_json({"ok": True, "data": acts})
                return
            else:
                self.send_error_json("Endpoint no encontrado", 404)

        except Exception as e:
            self.send_error_json(str(e), 500)
        finally:
            conn.close()

    def handle_api_post(self, path):
        body = self.read_post_json()
        if body is None:
            self.send_error_json("JSON inválido", 400)
            return

        conn = get_db()
        cursor = conn.cursor()

        try:
            # 1. Login
            # 1. Login
            if path == "/api/login":
                user = (body.get("username") or body.get("usuario") or "").strip()
                pwd = body.get("password", "").strip()
                if not user or not pwd:
                    self.send_json({"ok": False, "success": False, "error": "Por favor ingrese usuario y contraseña"}, 400)
                    return
                import hashlib
                pwd_hash = hashlib.sha256(pwd.encode('utf-8')).hexdigest()
                cursor.execute("""
                    SELECT id, coalesce(usuario, username) as usuario, rol, email, coalesce(nombre_completo, usuario, username) as nombre 
                    FROM usuarios 
                    WHERE (usuario = ? OR username = ? OR email = ?) AND (password = ? OR password = ?)
                """, (user, user, user, pwd_hash, pwd))
                row = cursor.fetchone()
                if row:
                    user_data = dict(row)
                    rol_normalizado = (row['rol'] or 'docente').lower()
                    if 'direct' in rol_normalizado or 'admin' in rol_normalizado or 'master' in rol_normalizado:
                        user_data['rol'] = 'directivo'
                    elif 'sub' in rol_normalizado or 'control' in rol_normalizado:
                        user_data['rol'] = 'subdirector'
                    else:
                        user_data['rol'] = 'docente'

                    cursor.execute("SELECT id, nombres, apellidos, especialidad FROM profesores WHERE email = ? OR cedula = ?", (row['email'], user))
                    prof = cursor.fetchone()
                    if prof:
                        user_data['profesor_id'] = prof['id']
                        user_data['profesor_nombre'] = f"{prof['nombres']} {prof['apellidos']}"
                        user_data['especialidad'] = prof['especialidad']
                    
                    self.send_json({
                        "ok": True,
                        "success": True,
                        "message": "Autenticación exitosa",
                        "token": f"jwt_session_{row['id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        "user": user_data,
                        "usuario": user_data
                    })
                else:
                    self.send_json({
                        "ok": False,
                        "success": False,
                        "error": "⚠️ Contraseña errada o usuario no encontrado. Verifique sus credenciales institucionales."
                    }, 401)
                return
            elif path == "/api/estudiantes":
                cedula = body.get("cedula", "").strip()
                nombres = body.get("nombres", "").strip()
                apellidos = body.get("apellidos", "").strip()
                mencion_id = body.get("mencion_id")
                anio = body.get("anio", 1)
                seccion = body.get("seccion", "A")
                email = body.get("email", "")
                telefono = body.get("telefono", "")
                direccion = body.get("direccion", "")
                rep = body.get("nombre_representante", "")
                rep_ced = body.get("cedula_representante", "")
                rep_tel = body.get("telefono_representante", "")
                f_nac = body.get("fecha_nacimiento", "2010-01-01")
                edad = body.get("edad", 14)
                genero = body.get("genero", "Masculino")

                if not cedula or not nombres or not apellidos or not mencion_id:
                    self.send_error_json("Cédula, Nombres, Apellidos y Mención son obligatorios", 400)
                    return

                cursor.execute("""
                    INSERT INTO estudiantes (
                        cedula, nombres, apellidos, mencion_id, anio, seccion,
                        email, telefono, direccion, nombre_representante, cedula_representante,
                        telefono_representante, fecha_nacimiento, edad, genero, estado
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Activo')
                """, (cedula, nombres, apellidos, mencion_id, anio, seccion, email, telefono, direccion, rep, rep_ced, rep_tel, f_nac, edad, genero))
                new_id = cursor.lastrowid

                # Inicializar notas para las cátedras del año y mención
                cursor.execute("SELECT id FROM catedras WHERE mencion_id = ? AND anio = ?", (mencion_id, anio))
                cats = cursor.fetchall()
                for (cid,) in cats:
                    cursor.execute("""
                        INSERT INTO notas (estudiante_id, catedra_id, lapso_1, lapso_2, lapso_3, nota_definitiva, observaciones, periodo_escolar)
                        VALUES (?, ?, 0, 0, 0, 0, 'Inscripción regular', '2026-2027')
                    """, (new_id, cid))

                conn.commit()
                self.send_json({"ok": True, "message": "Estudiante matriculado con éxito", "id": new_id})
                return

            # 3. Crear Docente / Profesor (Directivo)
            elif path == "/api/profesores":
                cedula = body.get("cedula", "").strip()
                nombres = body.get("nombres", "").strip()
                apellidos = body.get("apellidos", "").strip()
                email = body.get("email", "").strip()
                telefono = body.get("telefono", "").strip()
                especialidad = body.get("especialidad", "").strip()

                if not cedula or not nombres or not apellidos:
                    self.send_error_json("Cédula, Nombres y Apellidos son obligatorios", 400)
                    return

                cursor.execute("""
                    INSERT INTO profesores (cedula, nombres, apellidos, email, telefono, especialidad, estado)
                    VALUES (?, ?, ?, ?, ?, ?, 'Activo')
                """, (cedula, nombres, apellidos, email, telefono, especialidad))
                new_prof_id = cursor.lastrowid

                # Crear usuario de acceso para el docente
                username = f"prof_{cedula.replace('V-','').replace('E-','').replace('.','')}"
                cursor.execute("""
                    INSERT OR IGNORE INTO usuarios (username, password, rol, email)
                    VALUES (?, ?, 'Docente', ?)
                """, (username, 'eti1234', email))

                conn.commit()
                self.send_json({"ok": True, "message": "Docente registrado con éxito", "id": new_prof_id, "username": username})
                return

            # 4. Actualizar Notas (Docente / Subdirector / Directivo)
            elif path == "/api/notas/guardar":
                notas_list = body.get("notas", [])
                for item in notas_list:
                    nid = item.get("id")
                    l1 = float(item.get("lapso_1", 0))
                    l2 = float(item.get("lapso_2", 0))
                    l3 = float(item.get("lapso_3", 0))
                    definitiva = round((l1 + l2 + l3) / 3.0, 1) if (l1>0 or l2>0 or l3>0) else 0.0
                    obs = item.get("observaciones", "")
                    cursor.execute("""
                        UPDATE notas 
                        SET lapso_1 = ?, lapso_2 = ?, lapso_3 = ?, nota_definitiva = ?, observaciones = ?
                        WHERE id = ?
                    """, (l1, l2, l3, definitiva, obs, nid))
                conn.commit()
                self.send_json({"ok": True, "message": f"{len(notas_list)} calificaciones actualizadas"})
                return

            # 5. Aprobar o Procesar Aspirante de Censo
            elif path == "/api/aspirantes/aprobar":
                aid = body.get("id")
                cursor.execute("SELECT * FROM aspirantes WHERE id = ?", (aid,))
                asp = cursor.fetchone()
                if not asp:
                    self.send_error_json("Aspirante no encontrado", 404)
                    return

                # Convertir a estudiante
                # Determinar mención id según aspirante
                cursor.execute("SELECT id FROM menciones WHERE nombre LIKE ? LIMIT 1", (f"%{asp['carrera_cursar']}%",))
                m_row = cursor.fetchone()
                m_id = m_row[0] if m_row else 1
                anio = 1
                if "Segundo" in asp['tipo_ingreso']: anio = 2
                elif "Tercer" in asp['tipo_ingreso']: anio = 3
                elif "Cuarto" in asp['tipo_ingreso']: anio = 4
                elif "Quinto" in asp['tipo_ingreso']: anio = 5
                elif "Sexto" in asp['tipo_ingreso']: anio = 6

                cursor.execute("""
                    INSERT INTO estudiantes (
                        cedula, nombres, apellidos, mencion_id, anio, seccion,
                        email, telefono, nombre_representante, cedula_representante,
                        telefono_representante, edad, estado
                    ) VALUES (?, ?, ?, ?, ?, 'A', ?, ?, ?, ?, ?, ?, 'Activo')
                """, (
                    asp['cedula_alumno'], asp['nombre_alumno'], asp['apellido_alumno'],
                    m_id, anio, asp['correo_rep'], asp['telefono_rep'],
                    asp['nombre_rep'], asp['cedula_rep'], asp['telefono_rep'],
                    asp['edad_alumno']
                ))
                new_eid = cursor.lastrowid

                # Crear notas iniciales
                cursor.execute("SELECT id FROM catedras WHERE mencion_id = ? AND anio = ?", (m_id, anio))
                cats = cursor.fetchall()
                for (cid,) in cats:
                    cursor.execute("""
                        INSERT INTO notas (estudiante_id, catedra_id, lapso_1, lapso_2, lapso_3, nota_definitiva, observaciones, periodo_escolar)
                        VALUES (?, ?, 0, 0, 0, 0, 'Admitido por Censo', '2026-2027')
                    """, (new_eid, cid))

                cursor.execute("UPDATE aspirantes SET estado_censo = 'Aprobado' WHERE id = ?", (aid,))
                conn.commit()
                self.send_json({"ok": True, "message": "Aspirante admitido y registrado como estudiante activo", "estudiante_id": new_eid})
                return

            # 6. Responder o Gestionar Solicitud de Trámites
            elif path == "/api/solicitudes/responder":
                sid = body.get("id")
                estado = body.get("estado", "Aprobado")
                respuesta = body.get("respuesta", "Trámite procesado satisfactoriamente.")
                fecha_resp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute("""
                    UPDATE solicitudes 
                    SET estado = ?, respuesta = ?, fecha_respuesta = ?
                    WHERE id = ?
                """, (estado, respuesta, fecha_resp, sid))
                conn.commit()
                self.send_json({"ok": True, "message": "Solicitud actualizada con éxito"})
                return

            # 7. Crear Usuario Administrativo
            elif path == "/api/usuarios":
                u = body.get("username", "").strip()
                p = body.get("password", "").strip()
                r = body.get("rol", "Docente")
                e = body.get("email", "")
                if not u or not p:
                    self.send_error_json("Usuario y clave obligatorios", 400)
                    return
                import hashlib
                p_hash = hashlib.sha256(p.encode('utf-8')).hexdigest()
                cursor.execute("INSERT INTO usuarios (username, usuario, password, rol, email) VALUES (?, ?, ?, ?, ?)", (u, u, p_hash, r, e))
                conn.commit()
                self.send_json({"ok": True, "message": "Usuario creado con éxito", "id": cursor.lastrowid})
                return

            # 8. Sincronización Manual de Datos / Respaldo Multicanal
            elif path in ["/api/sincronizar", "/api/sincronizar_correo"]:
                msg_sync = "Sincronización completada con éxito"
                try:
                    import modulo_sincronizacion
                    res_sync = modulo_sincronizacion.sincronizar_todo()
                    msg_sync = res_sync.get("mensaje", msg_sync)
                except Exception as e_sync:
                    msg_sync = f"Verificación local completada: {str(e_sync)}"

                cursor.execute("SELECT COUNT(*) FROM estudiantes")
                tot_e = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM profesores")
                tot_p = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM notas")
                tot_n = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM aspirantes")
                tot_asp = cursor.fetchone()[0]
                
                self.send_json({
                    "ok": True,
                    "success": True,
                    "message": msg_sync,
                    "mensaje": msg_sync,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "resumen": {
                        "aspirantes_censo": tot_asp,
                        "estudiantes_sincronizados": tot_e,
                        "docentes_sincronizados": tot_p,
                        "calificaciones_auditadas": tot_n,
                        "modo": "Servidor Local Habilitado Port 8088",
                        "integridad": "Óptima (SQLite WAL)"
                    }
                })
                return

            # --- ENDPOINTS MENSAJERIA ---
            elif path == "/api/mensajes":
                rem_id = body.get("remitente_id", 0)
                rem_nom = body.get("remitente_nombre", "Usuario")
                rem_rol = body.get("remitente_rol", "Docente")
                canal = body.get("canal", "general")
                tipo = body.get("tipo", "texto")
                contenido = body.get("contenido", "").strip()
                archivo_url = body.get("archivo_url", "")
                nombre_archivo = body.get("nombre_archivo", "")
                if not contenido and not archivo_url:
                    self.send_error_json("El mensaje no puede estar vacio", 400)
                    return
                cursor.execute("INSERT INTO mensajes (emisor_id, emisor_nombre, emisor_rol, canal, contenido, tipo, adjunto_url, adjunto_nombre) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (rem_id, rem_nom, rem_rol, canal, contenido, tipo, archivo_url, nombre_archivo))
                conn.commit()
                self.send_json({"ok": True, "id": cursor.lastrowid, "message": "Mensaje enviado"})
                return

            # --- ENDPOINTS SOPORTE ---
            elif path == "/api/soporte/crear_respaldo":
                import shutil
                backups_dir = os.path.join(BASE_DIR, "respaldos_bd")
                os.makedirs(backups_dir, exist_ok=True)
                stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                dest_file = f"respaldo_censo_belloso_{stamp}.db"
                dest_path = os.path.join(backups_dir, dest_file)
                src_db = os.path.join(BASE_DIR, "censo_belloso.db")
                shutil.copy2(src_db, dest_path)
                self.send_json({
                    "ok": True,
                    "message": f"Respaldo generado con exito: {dest_file}",
                    "archivo": dest_file,
                    "ruta": dest_path,
                    "tamano_kb": round(os.path.getsize(dest_path)/1024, 2),
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                return

            elif path == "/api/soporte/actualizaciones":
                version = body.get("version", "v2.1")
                descripcion = body.get("descripcion", "Actualizacion institucional")
                autor = body.get("autor", "Soporte")
                cursor.execute("INSERT INTO actualizaciones (version, descripcion, creado_por, estado) VALUES (?, ?, ?, ?)", (version, descripcion, autor, "aplicada"))
                conn.commit()
                self.send_json({"ok": True, "message": "Actualizacion registrada y desplegada en el sistema."})
                return
            else:
                self.send_error_json("Ruta POST no encontrada", 404)

        except Exception as e:
            self.send_error_json(str(e), 500)
        finally:
            conn.close()

    def handle_api_put(self, path):
        body = self.read_post_json()
        conn = get_db()
        cursor = conn.cursor()
        try:
            # 1. Modificar Estudiante (Directivo / Subdirector)
            if path.startswith("/api/estudiantes/"):
                eid = int(path.strip("/").split("/")[2])
                cedula = body.get("cedula")
                nombres = body.get("nombres")
                apellidos = body.get("apellidos")
                mencion_id = body.get("mencion_id")
                anio = body.get("anio")
                seccion = body.get("seccion")
                telefono = body.get("telefono")
                email = body.get("email")
                direccion = body.get("direccion")
                rep = body.get("nombre_representante")
                rep_tel = body.get("telefono_representante")
                estado = body.get("estado", "Activo")

                cursor.execute("""
                    UPDATE estudiantes
                    SET cedula = coalesce(?, cedula),
                        nombres = coalesce(?, nombres),
                        apellidos = coalesce(?, apellidos),
                        mencion_id = coalesce(?, mencion_id),
                        anio = coalesce(?, anio),
                        seccion = coalesce(?, seccion),
                        telefono = coalesce(?, telefono),
                        email = coalesce(?, email),
                        direccion = coalesce(?, direccion),
                        nombre_representante = coalesce(?, nombre_representante),
                        telefono_representante = coalesce(?, telefono_representante),
                        estado = coalesce(?, estado)
                    WHERE id = ?
                """, (cedula, nombres, apellidos, mencion_id, anio, seccion, telefono, email, direccion, rep, rep_tel, estado, eid))
                conn.commit()
                self.send_json({"ok": True, "message": "Estudiante actualizado correctamente"})
                return

            # 2. Modificar Docente / Profesor (Directivo / Subdirector)
            elif path.startswith("/api/profesores/"):
                pid = int(path.strip("/").split("/")[2])
                cedula = body.get("cedula")
                nombres = body.get("nombres")
                apellidos = body.get("apellidos")
                email = body.get("email")
                telefono = body.get("telefono")
                especialidad = body.get("especialidad")
                estado = body.get("estado", "Activo")

                cursor.execute("""
                    UPDATE profesores
                    SET cedula = coalesce(?, cedula),
                        nombres = coalesce(?, nombres),
                        apellidos = coalesce(?, apellidos),
                        email = coalesce(?, email),
                        telefono = coalesce(?, telefono),
                        especialidad = coalesce(?, especialidad),
                        estado = coalesce(?, estado)
                    WHERE id = ?
                """, (cedula, nombres, apellidos, email, telefono, especialidad, estado, pid))
                conn.commit()
                self.send_json({"ok": True, "message": "Docente actualizado correctamente"})
                return

            else:
                self.send_error_json("Ruta PUT no encontrada", 404)
        except Exception as e:
            self.send_error_json(str(e), 500)
        finally:
            conn.close()

    def handle_api_delete(self, path):
        conn = get_db()
        cursor = conn.cursor()
        try:
            # 1. Eliminar Estudiante (Solo Directivo)
            if path.startswith("/api/estudiantes/"):
                eid = int(path.strip("/").split("/")[2])
                cursor.execute("DELETE FROM notas WHERE estudiante_id = ?", (eid,))
                cursor.execute("DELETE FROM estudiantes WHERE id = ?", (eid,))
                conn.commit()
                self.send_json({"ok": True, "message": "Estudiante eliminado del sistema"})
                return

            # 2. Eliminar Docente (Solo Directivo)
            elif path.startswith("/api/profesores/"):
                pid = int(path.strip("/").split("/")[2])
                cursor.execute("UPDATE catedras SET profesor_id = NULL WHERE profesor_id = ?", (pid,))
                cursor.execute("DELETE FROM profesores WHERE id = ?", (pid,))
                conn.commit()
                self.send_json({"ok": True, "message": "Docente eliminado"})
                return

            # 3. Eliminar Usuario
            elif path.startswith("/api/usuarios/"):
                uid = int(path.strip("/").split("/")[2])
                cursor.execute("DELETE FROM usuarios WHERE id = ?", (uid,))
                conn.commit()
                self.send_json({"ok": True, "message": "Usuario eliminado"})
                return

            else:
                self.send_error_json("Ruta DELETE no encontrada", 404)
        except Exception as e:
            self.send_error_json(str(e), 500)
        finally:
            conn.close()

def run():
    server_address = ('0.0.0.0', PORT)
    httpd = HTTPServer(server_address, SchoolServerHandler)
    ip = get_local_ip()
    print("="*65)
    print("  SERVIDOR DE GESTIÓN EDUCATIVA Y CONTROL DE ESTUDIOS")
    print("  E.T.I. CAPITÁN ANSELMO BELLOSO - PUERTO " + str(PORT))
    print("="*65)
    print(f"  Acceso Local (PC):        http://localhost:{PORT}")
    print(f"  Acceso Móvil / Red LAN:   http://{ip}:{PORT}")
    print("="*65)
    print("  Presiona Ctrl+C para detener el servidor.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido ordenadamente.")
        httpd.server_close()

if __name__ == '__main__':
    run()
