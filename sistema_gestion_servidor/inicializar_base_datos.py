import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'censo_belloso.db')

def inicializar_base_datos():
    """
    Crea la estructura relacional limpia para la E.T.I. Capitán Anselmo Belloso.
    Mantiene las 9 menciones oficiales y sus 135 cátedras, dejando las tablas
    de personal (profesores) y alumnado (estudiantes/aspirantes) en blanco
    listas para ser alimentadas por el personal de Control de Estudio.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. TABLA MENCIONES
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS menciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo TEXT UNIQUE NOT NULL,
        nombre TEXT NOT NULL,
        area TEXT NOT NULL,
        duracion_anios INTEGER DEFAULT 6,
        jefe_mencion TEXT,
        descripcion TEXT
    );
    ''')

    # 2. TABLA CÁTEDRAS / ASIGNATURAS
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS catedras (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mencion_id INTEGER REFERENCES menciones(id) ON DELETE CASCADE,
        codigo TEXT UNIQUE NOT NULL,
        nombre TEXT NOT NULL,
        anio INTEGER NOT NULL,
        horas_semanales INTEGER DEFAULT 4,
        tipo TEXT DEFAULT 'Teórica'
    );
    ''')

    # 3. TABLA PROFESORES (En blanco, lista para registrar a los docentes reales)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS profesores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cedula TEXT UNIQUE NOT NULL,
        nombres TEXT NOT NULL,
        apellidos TEXT NOT NULL,
        email TEXT NOT NULL,
        telefono TEXT,
        titulo TEXT,
        especialidad TEXT,
        mencion_id INTEGER REFERENCES menciones(id),
        estado TEXT DEFAULT 'Activo',
        foto_url TEXT DEFAULT 'logo.jpg'
    );
    ''')

    # 4. TABLA ESTUDIANTES (En blanco, lista para registrar al alumnado real)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS estudiantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cedula TEXT UNIQUE NOT NULL,
        nombres TEXT NOT NULL,
        apellidos TEXT NOT NULL,
        fecha_nacimiento TEXT,
        edad INTEGER,
        genero TEXT,
        email TEXT,
        telefono TEXT,
        direccion TEXT,
        mencion_id INTEGER REFERENCES menciones(id),
        anio INTEGER NOT NULL,
        seccion TEXT NOT NULL,
        nombre_representante TEXT,
        cedula_representante TEXT,
        telefono_representante TEXT,
        email_representante TEXT,
        estado TEXT DEFAULT 'Activo',
        foto_url TEXT DEFAULT 'logo.jpg'
    );
    ''')

    # 5. TABLA HORARIOS
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS horarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mencion_id INTEGER REFERENCES menciones(id),
        catedra_id INTEGER REFERENCES catedras(id),
        profesor_id INTEGER REFERENCES profesores(id),
        anio INTEGER NOT NULL,
        seccion TEXT NOT NULL,
        dia_semana TEXT NOT NULL,
        hora_inicio TEXT NOT NULL,
        hora_fin TEXT NOT NULL,
        aula_taller TEXT NOT NULL
    );
    ''')

    # 6. TABLA NOTAS
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS notas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        estudiante_id INTEGER REFERENCES estudiantes(id) ON DELETE CASCADE,
        catedra_id INTEGER REFERENCES catedras(id) ON DELETE CASCADE,
        profesor_id INTEGER REFERENCES profesores(id),
        lapso_1 REAL DEFAULT 0,
        lapso_2 REAL DEFAULT 0,
        lapso_3 REAL DEFAULT 0,
        nota_definitiva REAL DEFAULT 0,
        observaciones TEXT,
        periodo_escolar TEXT DEFAULT '2026-2027'
    );
    ''')

    # 7. TABLA CARNETS
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS carnets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_carnet TEXT UNIQUE NOT NULL,
        tipo TEXT NOT NULL, -- 'Estudiante' o 'Profesor'
        persona_id INTEGER NOT NULL,
        cedula TEXT NOT NULL,
        nombre_completo TEXT NOT NULL,
        mencion_cargo TEXT NOT NULL,
        fecha_emision TEXT NOT NULL,
        fecha_vencimiento TEXT NOT NULL,
        qr_data TEXT,
        estado TEXT DEFAULT 'Vigente'
    );
    ''')

    # 8. TABLA ASPIRANTES (Censo Escolar)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS aspirantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_rep TEXT,
        nacionalidad_rep TEXT,
        cedula_rep TEXT,
        correo_rep TEXT,
        telefono_rep TEXT,
        pais_origen TEXT,
        estado_rep TEXT,
        parroquia_rep TEXT,
        foto_rep_url TEXT,
        nombre_alumno TEXT,
        apellido_alumno TEXT,
        edad_alumno INTEGER,
        cedula_alumno TEXT UNIQUE,
        tipo_ingreso TEXT,
        carrera_cursar TEXT,
        foto_alumno_url TEXT,
        fecha_registro TEXT,
        estado_censo TEXT DEFAULT 'Pendiente',
        fecha_aprobacion TEXT,
        fecha_cita_inscripcion TEXT,
        hora_cita TEXT,
        observacion_comite TEXT,
        notificacion_enviada INTEGER DEFAULT 0
    );
    ''')

    # 9. TABLA USUARIOS
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        nombre_completo TEXT,
        rol TEXT DEFAULT 'Profesor',
        profesor_id INTEGER,
        ultimo_acceso TEXT
    );
    ''')

    # 10. TABLA AUDITORÍA
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS auditoria (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT,
        accion TEXT,
        modulo TEXT,
        detalle TEXT,
        fecha TEXT
    );
    ''')

    conn.commit()

    # --- POBLAR LAS 9 MENCIONES OFICIALES ---
    menciones_data = [
        ("TM", "Especialidad Transporte - Multimodal", "Transporte", 6, "Coordinación de Transporte", "Logística intermodal, aduanas, flotas y puertos"),
        ("TT", "Especialidad Transporte - Terrestre", "Transporte", 6, "Coordinación de Transporte", "Mecánica automotriz diesel/gasolina, inyección y diagnóstico"),
        ("MM", "Especialidad Industrial - Mención Metalmecánica", "Industrial", 6, "Coordinación Industrial", "Mecanizado por torno, fresa, CNC, matricería y soldadura"),
        ("EL", "Especialidad Industrial - Mención Electrónica", "Industrial", 6, "Coordinación Industrial", "Automatización, PLC, robótica, instrumentación y PCB"),
        ("MT", "Especialidad Industrial - Mención Mecánica Térmica", "Industrial", 6, "Coordinación Industrial", "Refrigeración comercial e industrial, HVAC, calderas y vapor"),
        ("QI", "Especialidad Industrial - Mención Química Industrial", "Industrial", 6, "Coordinación Industrial", "Procesos químicos, análisis instrumental y calidad"),
        ("RP", "Especialidad Hidrocarburos - Mención Refinación y Petroquímica", "Hidrocarburos", 6, "Coordinación Hidrocarburos", "Destilación, craqueo catalítico, polímeros y petroquímica"),
        ("PG", "Especialidad Hidrocarburos - Mención Petróleo y Gas", "Hidrocarburos", 6, "Coordinación Hidrocarburos", "Perforación, completación, pozos y plantas compresoras de gas"),
        ("TA", "Especialidad Agropecuaria - Mención Tecnología de los Alimentos", "Agropecuaria", 6, "Coordinación Agroalimentaria", "Procesamiento de lácteos, carnes, bromatología y HACCP")
    ]

    for cod, nom, area, dur, jefe, desc in menciones_data:
        cursor.execute('''
            INSERT OR IGNORE INTO menciones (codigo, nombre, area, duracion_anios, jefe_mencion, descripcion)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (cod, nom, area, dur, jefe, desc))

    conn.commit()

    # Cátedras
    cursor.execute("SELECT id, codigo FROM menciones")
    menciones_dict = {cod: mid for mid, cod in cursor.fetchall()}

    materias_comunes_basico = [
        ("CB-101", "Matemática Técnica", 1, 5, "Teórica"),
        ("CB-102", "Dibujo Técnico y Geometría Descriptiva", 1, 4, "Taller"),
        ("CB-103", "Física Aplicada", 2, 4, "Teórica"),
        ("CB-104", "Química General", 2, 4, "Laboratorio"),
        ("CB-105", "Tecnología de Materiales", 3, 3, "Teórica"),
        ("CB-106", "Seguridad e Higiene Industrial", 3, 3, "Teórica"),
        ("CB-107", "Taller de Iniciación Técnica Robinsoniana", 1, 6, "Taller"),
        ("CB-108", "Rotación de Talleres Industriales", 2, 6, "Taller"),
        ("CB-109", "Electricidad Básica y Circuitos", 3, 4, "Laboratorio"),
    ]

    materias_especialidad = {
        "TM": [
            ("TM-401", "Fundamentos del Transporte Multimodal", 4, 5, "Teórica"),
            ("TM-402", "Legislación y Régimen Aduanero I", 4, 4, "Teórica"),
            ("TM-501", "Operaciones Portuarias y Aeroportuarias", 5, 5, "Taller"),
            ("TM-502", "Gestión de Flotas y Logística", 5, 4, "Teórica"),
            ("TM-601", "Cadena de Suministro (Supply Chain)", 6, 6, "Teórica"),
            ("TM-602", "Pasantías Industriales de Transporte Multimodal", 6, 20, "Pasantía")
        ],
        "TT": [
            ("TT-401", "Tecnología del Motor de Combustión", 4, 6, "Taller"),
            ("TT-402", "Electricidad y Sistemas Automotrices", 4, 4, "Laboratorio"),
            ("TT-501", "Inyección Electrónica y Escáner", 5, 6, "Taller"),
            ("TT-502", "Transmisiones y Tren de Potencia", 5, 4, "Taller"),
            ("TT-601", "Diagnóstico Computarizado y Vehículos Eléctricos", 6, 6, "Taller"),
            ("TT-602", "Pasantías Profesionales en Mantenimiento Automotriz", 6, 20, "Pasantía")
        ],
        "MM": [
            ("MM-401", "Mecanizado por Torno Paralelo", 4, 6, "Taller"),
            ("MM-402", "Dibujo Mecánico y Diseño CAD 2D/3D", 4, 4, "Laboratorio"),
            ("MM-501", "Mecanizado en Fresadora y Rectificadora", 5, 6, "Taller"),
            ("MM-502", "Soldadura Especializada TIG/MIG/SMAW", 5, 4, "Taller"),
            ("MM-601", "Programación de Maquinaria CNC", 6, 6, "Laboratorio"),
            ("MM-602", "Pasantías Industriales en Fabricación Mecánica", 6, 20, "Pasantía")
        ],
        "EL": [
            ("EL-401", "Electrónica Analógica y Mediciones", 4, 5, "Laboratorio"),
            ("EL-402", "Electrónica Digital y Circuitos Impresos", 4, 5, "Laboratorio"),
            ("EL-501", "Automatización con PLC y Sensores", 5, 6, "Laboratorio"),
            ("EL-502", "Microcontroladores y Sistemas Embebidos", 5, 4, "Laboratorio"),
            ("EL-601", "Robótica Industrial y SCADA", 6, 6, "Laboratorio"),
            ("EL-602", "Pasantías en Sistemas Electrónicos y Potencia", 6, 20, "Pasantía")
        ],
        "MT": [
            ("MT-401", "Termodinámica y Ciclo de Refrigeración", 4, 5, "Teórica"),
            ("MT-402", "Taller de Tuberías y Soldadura de Cobre", 4, 5, "Taller"),
            ("MT-501", "Refrigeración Comercial e Industrial", 5, 6, "Taller"),
            ("MT-502", "Sistemas de Climatización Central HVAC", 5, 4, "Taller"),
            ("MT-601", "Calderas, Hornos y Plantas de Vapor", 6, 6, "Taller"),
            ("MT-602", "Pasantías en Refrigeración y Plantas Térmicas", 6, 20, "Pasantía")
        ],
        "QI": [
            ("QI-401", "Química Analítica Cuantitativa", 4, 5, "Laboratorio"),
            ("QI-402", "Técnicas de Laboratorio y Reactivos", 4, 5, "Laboratorio"),
            ("QI-501", "Operaciones Unitarias en Procesos Químicos", 5, 6, "Taller"),
            ("QI-502", "Tratamiento de Aguas y Efluentes", 5, 4, "Laboratorio"),
            ("QI-601", "Control de Calidad e Instrumental Químico", 6, 6, "Laboratorio"),
            ("QI-602", "Pasantías Industriales en Plantas Químicas", 6, 20, "Pasantía")
        ],
        "RP": [
            ("RP-401", "Caracterización y Ensayos de Crudos", 4, 5, "Laboratorio"),
            ("RP-402", "Diagramas de Tuberías y P&ID", 4, 4, "Taller"),
            ("RP-501", "Destilación Atmosférica y Craqueo", 5, 6, "Teórica"),
            ("RP-502", "Plantas de Polímeros y Petroquímica", 5, 4, "Teórica"),
            ("RP-601", "Seguridad Operacional Petrolera (SIAHO)", 6, 6, "Teórica"),
            ("RP-602", "Pasantías en Refinerías y Complejos Petroquímicos", 6, 20, "Pasantía")
        ],
        "PG": [
            ("PG-401", "Geología del Petróleo y Fluidos de Perforación", 4, 5, "Laboratorio"),
            ("PG-402", "Equipos de Taladro y Perforación", 4, 4, "Taller"),
            ("PG-501", "Completación y Levantamiento Artificial (LAG)", 5, 6, "Teórica"),
            ("PG-502", "Estaciones de Flujo y Separación Crudo-Gas", 5, 4, "Teórica"),
            ("PG-601", "Compresión y Transporte de Gas Natural", 6, 6, "Taller"),
            ("PG-602", "Pasantías en Pozos y Plantas de Extracción de Gas", 6, 20, "Pasantía")
        ],
        "TA": [
            ("TA-401", "Bioquímica y Microbiología de Alimentos", 4, 5, "Laboratorio"),
            ("TA-402", "Buenas Prácticas de Manufactura (BPM)", 4, 4, "Teórica"),
            ("TA-501", "Tecnología de Lácteos y Derivados", 5, 6, "Taller"),
            ("TA-502", "Tecnología de Cárnicos y Embutidos", 5, 4, "Taller"),
            ("TA-601", "Sistemas de Inocuidad HACCP y Bromatología", 6, 6, "Laboratorio"),
            ("TA-602", "Pasantías en Plantas Agroalimentarias", 6, 20, "Pasantía")
        ]
    }

    for cod, mid in menciones_dict.items():
        for c_cod, c_nom, c_anio, c_hor, c_tip in materias_comunes_basico:
            full_cod = f"{cod}-{c_cod}"
            cursor.execute('''
                INSERT OR IGNORE INTO catedras (mencion_id, codigo, nombre, anio, horas_semanales, tipo)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (mid, full_cod, c_nom, c_anio, c_hor, c_tip))
            
        if cod in materias_especialidad:
            for c_cod, c_nom, c_anio, c_hor, c_tip in materias_especialidad[cod]:
                cursor.execute('''
                    INSERT OR IGNORE INTO catedras (mencion_id, codigo, nombre, anio, horas_semanales, tipo)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (mid, c_cod, c_nom, c_anio, c_hor, c_tip))

    conn.commit()

    # Usuarios administrativos institucionales
    usuarios_base = [
        ('admin', 'admin2026*', 'Administrador del Sistema', 'Administrador'),
        ('controldeestudio', 'control2026*', 'Jefatura de Control de Estudio', 'Control de Estudio'),
        ('direccion', 'direccion2026*', 'Dirección General del Plantel', 'Directivo')
    ]
    for u, p, n, r in usuarios_base:
        cursor.execute("SELECT id FROM usuarios WHERE usuario = ?", (u,))
        if not cursor.fetchone():
            cursor.execute('''
                INSERT INTO usuarios (usuario, password, nombre_completo, rol)
                VALUES (?, ?, ?, ?)
            ''', (u, p, n, r))

    conn.commit()
    conn.close()
    print("✅ Estructura base verificada: Menciones y Cátedras activas. Personal y Estudiantes en blanco.")

if __name__ == '__main__':
    inicializar_base_datos()
