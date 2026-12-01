import os
import shutil
import sqlite3
import subprocess
from datetime import datetime

from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QComboBox, QTableWidget, QTableWidgetItem, 
    QMessageBox, QFileDialog, QGroupBox, QFormLayout, QSplitter, 
    QHeaderView, QTabWidget, QProgressBar, QTextEdit, QDateEdit, 
    QCheckBox, QFrame, QSizePolicy
)
from PyQt6.QtGui import QColor, QFont, QPixmap
from PyQt6.QtCore import Qt, QDate

from modulo_carnetizacion import VentanaCarnetizacion

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "censo_belloso.db")
DOCS_DIR = os.path.join(BASE_DIR, "documentos_alumnos")
os.makedirs(DOCS_DIR, exist_ok=True)

ESTILO_EXPEDIENTE = """
    QDialog {
        background-color: #0b1329;
        color: #f8fafc;
        font-family: 'Segoe UI', system-ui, sans-serif;
    }
    QTabWidget::pane {
        border: 1px solid #203554;
        background: #0f1c35;
        border-radius: 8px;
    }
    QTabBar::tab {
        background: #152238;
        color: #94a3b8;
        padding: 10px 18px;
        margin-right: 3px;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        font-weight: bold;
        font-size: 13px;
    }
    QTabBar::tab:selected {
        background: #1e3a8a;
        color: #f59e0b;
        border-bottom: 2px solid #f59e0b;
    }
    QGroupBox {
        border: 1px solid #203554;
        border-radius: 8px;
        margin-top: 14px;
        font-weight: bold;
        color: #f59e0b;
        padding-top: 18px;
    }
    QGroupBox::title { subcontrol-origin: margin; left: 15px; }
    QLabel { color: #cbd5e1; font-size: 13px; font-weight: 600; }
    QLineEdit, QComboBox, QTextEdit, QDateEdit {
        background-color: #152238;
        color: #ffffff;
        border: 1.5px solid #283e60;
        border-radius: 6px;
        padding: 8px 12px;
        font-size: 13px;
    }
    QLineEdit:focus, QComboBox:focus, QTextEdit:focus, QDateEdit:focus {
        border: 1.5px solid #f59e0b;
        background-color: #1a2a47;
    }
    QPushButton {
        background: #1e3a8a;
        color: #ffffff;
        border-radius: 6px;
        padding: 9px 16px;
        font-weight: bold;
        border: 1px solid #3b82f6;
    }
    QPushButton:hover { background: #2563eb; }
    QPushButton#btnGuardar {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #059669, stop:1 #10b981);
        border: none;
    }
    QPushButton#btnGuardar:hover { background: #047857; }
    QPushButton#btnGold {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #d97706, stop:1 #f59e0b);
        border: none;
    }
    QPushButton#btnGold:hover { background: #b45309; }
    QPushButton#btnRojo {
        background: #991b1b; border: 1px solid #ef4444;
    }
    QPushButton#btnRojo:hover { background: #dc2626; }
    QTableWidget {
        background-color: #152238;
        color: #ffffff;
        gridline-color: #283e60;
        border: 1px solid #203554;
        border-radius: 6px;
    }
    QHeaderView::section {
        background-color: #0b1329;
        color: #f59e0b;
        padding: 7px;
        font-weight: bold;
        border: 1px solid #203554;
    }
    QProgressBar {
        border: 1px solid #283e60;
        border-radius: 8px;
        text-align: center;
        background-color: #152238;
        color: #ffffff;
        font-weight: bold;
    }
    QProgressBar::chunk {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #d97706, stop:1 #10b981);
        border-radius: 7px;
    }
"""

class VentanaExpediente360(QDialog):
    """
    Expediente 360 del Estudiante:
    - Pestaña 1: Ficha Integral & Representante
    - Pestaña 2: Historial Académico, Notas y Avance de Pensum %
    - Pestaña 3: Conducta, Reposo Médico y Salud
    - Pestaña 4: Repositorio Digital de Documentos (PDFs, Cédula, Actas, Cursos)
    """
    def __init__(self, estudiante_id, parent=None):
        super().__init__(parent)
        self.estudiante_id = estudiante_id
        self.setWindowTitle(f"Expediente Digital 360° • Estudiante ID: {estudiante_id}")
        self.resize(1000, 750)
        self.setStyleSheet(ESTILO_EXPEDIENTE)

        main_layout = QVBoxLayout(self)

        # Barra de Encabezado Superior
        self.header_frame = QFrame()
        self.header_frame.setStyleSheet("background: #152238; border: 1px solid #203554; border-radius: 10px; padding: 12px;")
        h_head = QHBoxLayout(self.header_frame)
        
        self.lbl_head_nom = QLabel("<b>CARGANDO EXPEDIENTE...</b>")
        self.lbl_head_nom.setStyleSheet("font-size: 17px; color: #f59e0b;")
        self.lbl_head_mencion = QLabel("Mención: -")
        self.lbl_head_mencion.setStyleSheet("font-size: 13px; color: #cbd5e1;")
        self.lbl_head_promedio = QLabel("Promedio: 0.00 pts")
        self.lbl_head_promedio.setStyleSheet("font-size: 14px; font-weight: bold; color: #10b981; background: #0b1329; padding: 4px 10px; border-radius: 6px;")

        btn_carnet_directo = QPushButton("🪪 Ver Carnet")
        btn_carnet_directo.setObjectName("btnGold")
        btn_carnet_directo.clicked.connect(self.abrir_carnet_individual)

        h_head.addWidget(self.lbl_head_nom)
        h_head.addSpacing(20)
        h_head.addWidget(self.lbl_head_mencion)
        h_head.addStretch()
        h_head.addWidget(self.lbl_head_promedio)
        h_head.addSpacing(10)
        h_head.addWidget(btn_carnet_directo)

        main_layout.addWidget(self.header_frame)

        # Tabs de Navegación del Expediente
        self.tabs = QTabWidget()
        
        self.tab_general = QWidget()
        self.tab_academico = QWidget()
        self.tab_salud_conducta = QWidget()
        self.tab_documentos = QWidget()

        self.crear_tab_general()
        self.crear_tab_academico()
        self.crear_tab_salud_conducta()
        self.crear_tab_documentos()

        self.tabs.addTab(self.tab_general, "👤 Ficha & Representante")
        self.tabs.addTab(self.tab_academico, "📊 Calificaciones & Avance Pensum")
        self.tabs.addTab(self.tab_salud_conducta, "🩺 Conducta, Reposo & Salud")
        self.tabs.addTab(self.tab_documentos, "📁 Documentos Digitales (PDF)")

        main_layout.addWidget(self.tabs)

        # Botonera Inferior
        h_foot = QHBoxLayout()
        btn_cerrar = QPushButton("Cerrar")
        btn_cerrar.clicked.connect(self.accept)
        btn_guardar_todo = QPushButton("💾 Guardar Cambios del Expediente")
        btn_guardar_todo.setObjectName("btnGuardar")
        btn_guardar_todo.clicked.connect(self.guardar_expediente_completo)

        h_foot.addStretch()
        h_foot.addWidget(btn_cerrar)
        h_foot.addWidget(btn_guardar_todo)
        main_layout.addLayout(h_foot)

        self.cargar_datos_estudiante()

    # -------------------------------------------------------------------------
    # TAB 1: DATOS PERSONALES Y REPRESENTANTE
    # -------------------------------------------------------------------------
    def crear_tab_general(self):
        layout = QVBoxLayout(self.tab_general)

        h_split = QHBoxLayout()

        # Datos del Estudiante
        box_est = QGroupBox("Datos Personales del Estudiante")
        f_est = QFormLayout(box_est)
        self.in_ci = QLineEdit()
        self.in_nombres = QLineEdit()
        self.in_apellidos = QLineEdit()
        self.in_email = QLineEdit()
        self.in_tel = QLineEdit()
        self.in_dir = QLineEdit()
        self.in_mencion = QComboBox()
        self.in_anio = QComboBox()
        for a in range(1, 7): self.in_anio.addItem(f"{a}° Año", a)
        self.in_seccion = QComboBox()
        self.in_seccion.addItems(["A", "B", "C", "D"])
        self.in_estado = QComboBox()
        self.in_estado.addItems(["Activo", "En Reposo", "Graduado", "Retirado", "Suspendido"])

        f_est.addRow("Cédula Identidad:", self.in_ci)
        f_est.addRow("Nombres:", self.in_nombres)
        f_est.addRow("Apellidos:", self.in_apellidos)
        f_est.addRow("Correo Electrónico:", self.in_email)
        f_est.addRow("Teléfono Contacto:", self.in_tel)
        f_est.addRow("Dirección Habitación:", self.in_dir)
        f_est.addRow("Mención Técnica:", self.in_mencion)
        
        h_asig = QHBoxLayout()
        h_asig.addWidget(self.in_anio)
        h_asig.addWidget(QLabel("Sección:"))
        h_asig.addWidget(self.in_seccion)
        f_est.addRow("Año y Sección:", h_asig)
        f_est.addRow("Estatus Escolar:", self.in_estado)

        h_split.addWidget(box_est)

        # Datos del Representante
        box_rep = QGroupBox("Información del Representante Legal")
        f_rep = QFormLayout(box_rep)
        self.in_rep_nom = QLineEdit()
        self.in_rep_ci = QLineEdit()
        self.in_rep_paren = QComboBox()
        self.in_rep_paren.addItems(["Madre", "Padre", "Tutor Legal", "Abuelo/a", "Tío/a", "Otro"])
        self.in_rep_tel = QLineEdit()
        self.in_rep_email = QLineEdit()
        self.in_rep_ocup = QLineEdit()
        self.in_rep_dir = QLineEdit()

        f_rep.addRow("Nombre Completo:", self.in_rep_nom)
        f_rep.addRow("Cédula Representante:", self.in_rep_ci)
        f_rep.addRow("Parentesco:", self.in_rep_paren)
        f_rep.addRow("Teléfono Móvil:", self.in_rep_tel)
        f_rep.addRow("Correo Electrónico:", self.in_rep_email)
        f_rep.addRow("Ocupación / Empleo:", self.in_rep_ocup)
        f_rep.addRow("Dirección Habitación:", self.in_rep_dir)

        h_split.addWidget(box_rep)
        layout.addLayout(h_split)

        # Cursos realizados
        box_cursos = QGroupBox("Cursos Técnicos, Talleres o Habilidades Previas")
        v_c = QVBoxLayout(box_cursos)
        self.txt_cursos = QTextEdit()
        self.txt_cursos.setPlaceholderText("Ej: Curso de Soldadura Básica (INCES), Certificación en Ofimática, Robótica Infantil...")
        self.txt_cursos.setMaximumHeight(85)
        v_c.addWidget(self.txt_cursos)
        layout.addWidget(box_cursos)

    # -------------------------------------------------------------------------
    # TAB 2: CALIFICACIONES, CARGA DE NOTAS Y AVANCE DE PENSUM
    # -------------------------------------------------------------------------
    def crear_tab_academico(self):
        layout = QVBoxLayout(self.tab_academico)

        # Barra de Avance del Pensum
        box_pensum = QGroupBox("📈 Progreso Académico y Avance en la Especialidad Técnica")
        v_p = QVBoxLayout(box_pensum)
        
        self.bar_progreso = QProgressBar()
        self.bar_progreso.setRange(0, 100)
        self.bar_progreso.setValue(0)
        self.bar_progreso.setFormat("Avance del Pensum: %p% (0 de 0 cátedras aprobadas)")
        v_p.addWidget(self.bar_progreso)
        layout.addWidget(box_pensum)

        # Carga rápida de Notas
        box_carga = QGroupBox("➕ Cargar / Actualizar Calificación de Asignatura")
        f_c = QHBoxLayout(box_carga)
        
        self.combo_materia_nota = QComboBox()
        self.in_lapso1 = QLineEdit()
        self.in_lapso1.setPlaceholderText("Lapso 1 (0-20)")
        self.in_lapso2 = QLineEdit()
        self.in_lapso2.setPlaceholderText("Lapso 2 (0-20)")
        self.in_lapso3 = QLineEdit()
        self.in_lapso3.setPlaceholderText("Lapso 3 (0-20)")

        btn_guardar_nota = QPushButton("Guardar Nota")
        btn_guardar_nota.setObjectName("btnGuardar")
        btn_guardar_nota.clicked.connect(self.agregar_o_actualizar_nota)

        f_c.addWidget(QLabel("Cátedra:"))
        f_c.addWidget(self.combo_materia_nota, 2)
        f_c.addWidget(self.in_lapso1)
        f_c.addWidget(self.in_lapso2)
        f_c.addWidget(self.in_lapso3)
        f_c.addWidget(btn_guardar_nota)
        layout.addWidget(box_carga)

        # Tabla de Notas Registradas
        self.tabla_notas = QTableWidget()
        self.tabla_notas.setColumnCount(7)
        self.tabla_notas.setHorizontalHeaderLabels([
            "ID", "CÁTEDRA / ASIGNATURA", "LAPSO 1", "LAPSO 2", "LAPSO 3", "DEFINITIVA", "ESTATUS"
        ])
        self.tabla_notas.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tabla_notas)

    # -------------------------------------------------------------------------
    # TAB 3: CONDUCTA, REPOSO MÉDICO Y SALUD
    # -------------------------------------------------------------------------
    def crear_tab_salud_conducta(self):
        layout = QVBoxLayout(self.tab_salud_conducta)

        # Módulo de Conducta Escolar
        box_cond = QGroupBox("Estatus de Conducta y Disciplina")
        f_cond = QFormLayout(box_cond)
        self.combo_conducta = QComboBox()
        self.combo_conducta.addItems(["Excelente (A)", "Buena (B)", "Regular (C) - En Observación", "Deficiente (D) - Compromiso Firmado"])
        self.txt_obs_conducta = QTextEdit()
        self.txt_obs_conducta.setPlaceholderText("Observaciones del departamento de Orientación y Bienestar Estudiantil...")
        self.txt_obs_conducta.setMaximumHeight(80)

        f_cond.addRow("Calificación de Conducta:", self.combo_conducta)
        f_cond.addRow("Observaciones Disciplinarias:", self.txt_obs_conducta)
        layout.addWidget(box_cond)

        # Módulo de Reposo Médico
        box_rep_med = QGroupBox("🩺 Control de Reposo Médico / Incapacidad Temporal")
        f_rm = QFormLayout(box_rep_med)
        
        self.chk_en_reposo = QCheckBox("Estudiante actualmente en reposo médico justificado")
        self.chk_en_reposo.setStyleSheet("font-size: 14px; font-weight: bold; color: #f59e0b;")
        
        h_fechas_rep = QHBoxLayout()
        self.date_ini_reposo = QDateEdit()
        self.date_ini_reposo.setCalendarPopup(True)
        self.date_ini_reposo.setDate(QDate.currentDate())
        self.date_fin_reposo = QDateEdit()
        self.date_fin_reposo.setCalendarPopup(True)
        self.date_fin_reposo.setDate(QDate.currentDate().addDays(7))
        h_fechas_rep.addWidget(QLabel("Desde:"))
        h_fechas_rep.addWidget(self.date_ini_reposo)
        h_fechas_rep.addWidget(QLabel("Hasta:"))
        h_fechas_rep.addWidget(self.date_fin_reposo)

        self.txt_motivo_reposo = QLineEdit()
        self.txt_motivo_reposo.setPlaceholderText("Diagnóstico médico o motivo de la ausencia...")

        f_rm.addRow("Estatus Médico:", self.chk_en_reposo)
        f_rm.addRow("Período de Reposo:", h_fechas_rep)
        f_rm.addRow("Diagnóstico / Motivo:", self.txt_motivo_reposo)
        layout.addWidget(box_rep_med)

        # Datos Clínicos / Tipo de Sangre
        box_salud = QGroupBox("Datos de Salud y Emergencia")
        f_sal = QFormLayout(box_salud)
        self.combo_sangre = QComboBox()
        self.combo_sangre.addItems(["O+", "O-", "A+", "A-", "B+", "B-", "AB+", "AB-", "No Determinado"])
        self.txt_condicion_medica = QLineEdit()
        self.txt_condicion_medica.setPlaceholderText("Alergias, asma, tratamientos prolongados, etc.")

        f_sal.addRow("Grupo Sanguíneo:", self.combo_sangre)
        f_sal.addRow("Condición Médica / Alergias:", self.txt_condicion_medica)
        layout.addWidget(box_salud)

    # -------------------------------------------------------------------------
    # TAB 4: REPOSITORIO DIGITAL DE DOCUMENTOS (PDF)
    # -------------------------------------------------------------------------
    def crear_tab_documentos(self):
        layout = QVBoxLayout(self.tab_documentos)

        # Barra de carga de archivos
        box_subir = QGroupBox("📄 Cargar Documento Digital (PDF o Imagen)")
        h_sub = QHBoxLayout(box_subir)

        self.combo_tipo_doc = QComboBox()
        self.combo_tipo_doc.addItems([
            "Acta de Nacimiento", "Cédula de Identidad", "Notas Certificadas", 
            "Constancia de Reposo Médico", "Certificado de Curso / Taller", 
            "Constancia de Promoción", "Ficha Médica", "Otro Recaudo"
        ])
        
        self.txt_doc_obs = QLineEdit()
        self.txt_doc_obs.setPlaceholderText("Descripción u observación del documento...")

        btn_adjuntar_pdf = QPushButton("📁 Seleccionar Archivo PDF/Imagen")
        btn_adjuntar_pdf.setObjectName("btnGold")
        btn_adjuntar_pdf.clicked.connect(self.subir_documento_alumno)

        h_sub.addWidget(QLabel("Tipo:"))
        h_sub.addWidget(self.combo_tipo_doc)
        h_sub.addWidget(self.txt_doc_obs)
        h_sub.addWidget(btn_adjuntar_pdf)
        layout.addWidget(box_subir)

        # Tabla de Documentos
        self.tabla_docs = QTableWidget()
        self.tabla_docs.setColumnCount(5)
        self.tabla_docs.setHorizontalHeaderLabels([
            "ID", "TIPO DOCUMENTO", "NOMBRE DE ARCHIVO", "FECHA SUBIDA", "ACCIONES"
        ])
        self.tabla_docs.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tabla_docs)

    # -------------------------------------------------------------------------
    # MÉTODOS DE DATOS Y LÓGICA DEL EXPEDIENTE
    # -------------------------------------------------------------------------
    def cargar_datos_estudiante(self):
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            
            # Cargar menciones en combo
            self.in_mencion.clear()
            for row in cursor.execute("SELECT id, nombre FROM menciones ORDER BY id"):
                self.in_mencion.addItem(row[1], row[0])

            # Datos del alumno
            cursor.execute('''
                SELECT e.cedula, e.nombres, e.apellidos, e.email, e.telefono, e.direccion,
                       e.mencion_id, e.anio, e.seccion, e.estado,
                       e.nombre_representante, e.cedula_representante, e.parentesco_rep,
                       e.telefono_representante, e.email_representante, e.ocupacion_rep, e.direccion_rep,
                       e.conducta_estatus, e.observaciones_conducta, e.en_reposo, e.motivo_reposo,
                       e.fecha_inicio_reposo, e.fecha_fin_reposo, e.tipo_sangre, e.condicion_medica,
                       e.cursos_talleres, e.promedio_general, m.nombre
                FROM estudiantes e
                JOIN menciones m ON e.mencion_id = m.id
                WHERE e.id = ?
            ''', (self.estudiante_id,))
            r = cursor.fetchone()

        if not r:
            QMessageBox.critical(self, "Error", "No se encontró el estudiante.")
            self.reject()
            return

        # Actualizar Cabecera
        nom_full = f"{r[1]} {r[2]} (C.I: {r[0]})"
        self.lbl_head_nom.setText(f"<b>{nom_full.upper()}</b>")
        self.lbl_head_mencion.setText(f"Mención: <b>{r[27]}</b> ({r[7]}° '{r[8]}')")
        prom = r[26] or 0.0
        self.lbl_head_promedio.setText(f"Promedio: {prom:.2f} pts")

        # Cargar Tab 1
        self.in_ci.setText(r[0] or "")
        self.in_nombres.setText(r[1] or "")
        self.in_apellidos.setText(r[2] or "")
        self.in_email.setText(r[3] or "")
        self.in_tel.setText(r[4] or "")
        self.in_dir.setText(r[5] or "")
        
        idx_m = self.in_mencion.findData(r[6])
        if idx_m >= 0: self.in_mencion.setCurrentIndex(idx_m)
        idx_a = self.in_anio.findData(r[7])
        if idx_a >= 0: self.in_anio.setCurrentIndex(idx_a)
        idx_s = self.in_seccion.findText(r[8] or "A")
        if idx_s >= 0: self.in_seccion.setCurrentIndex(idx_s)
        idx_est = self.in_estado.findText(r[9] or "Activo")
        if idx_est >= 0: self.in_estado.setCurrentIndex(idx_est)

        self.in_rep_nom.setText(r[10] or "")
        self.in_rep_ci.setText(r[11] or "")
        idx_par = self.in_rep_paren.findText(r[12] or "Madre")
        if idx_par >= 0: self.in_rep_paren.setCurrentIndex(idx_par)
        self.in_rep_tel.setText(r[13] or "")
        self.in_rep_email.setText(r[14] or "")
        self.in_rep_ocup.setText(r[15] or "")
        self.in_rep_dir.setText(r[16] or "")
        self.txt_cursos.setPlainText(r[25] or "")

        # Cargar Tab 3 (Salud y Conducta)
        idx_c = self.combo_conducta.findText(r[17] or "Excelente (A)")
        if idx_c >= 0: self.combo_conducta.setCurrentIndex(idx_c)
        self.txt_obs_conducta.setPlainText(r[18] or "")
        self.chk_en_reposo.setChecked(bool(r[19]))
        self.txt_motivo_reposo.setText(r[20] or "")
        if r[21]: self.date_ini_reposo.setDate(QDate.fromString(r[21], "yyyy-MM-dd"))
        if r[22]: self.date_fin_reposo.setDate(QDate.fromString(r[22], "yyyy-MM-dd"))
        idx_sg = self.combo_sangre.findText(r[23] or "O+")
        if idx_sg >= 0: self.combo_sangre.setCurrentIndex(idx_sg)
        self.txt_condicion_medica.setText(r[24] or "")

        # Cargar materias en combo de carga de notas
        self.cargar_materias_para_notas(r[6])
        # Cargar Tablas de Notas y Documentos
        self.cargar_tabla_notas()
        self.cargar_tabla_documentos()

    def cargar_materias_para_notas(self, mencion_id):
        self.combo_materia_nota.clear()
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            for cid, cnom, canio in c.execute("SELECT id, nombre, anio FROM catedras WHERE mencion_id = ? ORDER BY anio, nombre", (mencion_id,)):
                self.combo_materia_nota.addItem(f"{canio}° Año - {cnom}", cid)

    def cargar_tabla_notas(self):
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute('''
                SELECT n.id, c.nombre, n.lapso_1, n.lapso_2, n.lapso_3, n.nota_definitiva
                FROM notas n
                JOIN catedras c ON n.catedra_id = c.id
                WHERE n.estudiante_id = ?
                ORDER BY c.anio, c.nombre
            ''', (self.estudiante_id,))
            rows = c.fetchall()

            # Calcular total materias de la mención para avance de pensum
            c.execute('''
                SELECT count(*) FROM catedras WHERE mencion_id = (SELECT mencion_id FROM estudiantes WHERE id = ?)
            ''', (self.estudiante_id,))
            totales_mencion = c.fetchone()[0] or 1

        self.tabla_notas.setRowCount(len(rows))
        aprobadas = 0
        suma_prom = 0.0

        for i, row in enumerate(rows):
            nid, materia, l1, l2, l3, ndef = row
            self.tabla_notas.setItem(i, 0, QTableWidgetItem(str(nid)))
            self.tabla_notas.setItem(i, 1, QTableWidgetItem(materia))
            self.tabla_notas.setItem(i, 2, QTableWidgetItem(f"{l1:.1f}"))
            self.tabla_notas.setItem(i, 3, QTableWidgetItem(f"{l2:.1f}"))
            self.tabla_notas.setItem(i, 4, QTableWidgetItem(f"{l3:.1f}"))
            
            it_def = QTableWidgetItem(f"{ndef:.1f}")
            it_def.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            self.tabla_notas.setItem(i, 5, it_def)

            if ndef >= 10:
                aprobadas += 1
                it_est = QTableWidgetItem("✅ APROBADA")
                it_est.setForeground(QColor("#10b981"))
            else:
                it_est = QTableWidgetItem("⚠️ PENDIENTE / APLAZADA")
                it_est.setForeground(QColor("#ef4444"))
            self.tabla_notas.setItem(i, 6, it_est)

            suma_prom += ndef

        # Actualizar avance del pensum
        porcentaje = round((aprobadas / totales_mencion) * 100, 1)
        self.bar_progreso.setValue(int(porcentaje))
        self.bar_progreso.setFormat(f"Avance del Pensum: {porcentaje}% ({aprobadas} de {totales_mencion} cátedras aprobadas)")

        if len(rows) > 0:
            promedio_real = suma_prom / len(rows)
            self.lbl_head_promedio.setText(f"Promedio: {promedio_real:.2f} pts")

    def agregar_o_actualizar_nota(self):
        cid = self.combo_materia_nota.currentData()
        if not cid: return

        try:
            l1 = float(self.in_lapso1.text().strip() or 0)
            l2 = float(self.in_lapso2.text().strip() or 0)
            l3 = float(self.in_lapso3.text().strip() or 0)
            ndef = round((l1 + l2 + l3) / 3, 1)
        except ValueError:
            QMessageBox.warning(self, "Valor Inválido", "Las notas deben ser números entre 0 y 20.")
            return

        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            # Buscar profesor de la materia
            c.execute("SELECT profesor_id FROM horarios WHERE catedra_id = ? LIMIT 1", (cid,))
            prof_row = c.fetchone()
            pid = prof_row[0] if prof_row else 1

            c.execute("SELECT id FROM notas WHERE estudiante_id = ? AND catedra_id = ?", (self.estudiante_id, cid))
            n_row = c.fetchone()
            if n_row:
                c.execute('''
                    UPDATE notas SET lapso_1=?, lapso_2=?, lapso_3=?, nota_definitiva=?
                    WHERE id=?
                ''', (l1, l2, l3, ndef, n_row[0]))
            else:
                c.execute('''
                    INSERT INTO notas (estudiante_id, catedra_id, profesor_id, lapso_1, lapso_2, lapso_3, nota_definitiva)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (self.estudiante_id, cid, pid, l1, l2, l3, ndef))
            conn.commit()

        self.cargar_tabla_notas()
        self.in_lapso1.clear(); self.in_lapso2.clear(); self.in_lapso3.clear()
        QMessageBox.information(self, "Nota Guardada", "Calificación registrada satisfactoriamente.")

    # -------------------------------------------------------------------------
    # DOCUMENTOS PDF
    # -------------------------------------------------------------------------
    def subir_documento_alumno(self):
        archivo, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar Documento del Estudiante", "",
            "Documentos Digitales (*.pdf *.png *.jpg *.jpeg *.doc *.docx)"
        )
        if not archivo:
            return

        tipo = self.combo_tipo_doc.currentText()
        obs = self.txt_doc_obs.text().strip()
        nom_base = os.path.basename(archivo)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        nuevo_nombre = f"est_{self.estudiante_id}_{tipo.replace(' ', '_')}_{ts}_{nom_base}"
        destino = os.path.join(DOCS_DIR, nuevo_nombre)

        try:
            shutil.copy2(archivo, destino)
            tam = os.path.getsize(destino)
            fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            with sqlite3.connect(DB_PATH) as conn:
                conn.execute('''
                    INSERT INTO documentos_estudiantes (estudiante_id, tipo_documento, nombre_archivo, ruta_archivo, tamanio_bytes, fecha_subida, observaciones)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (self.estudiante_id, tipo, nom_base, nuevo_nombre, tam, fecha, obs))
                conn.commit()

            self.cargar_tabla_documentos()
            self.txt_doc_obs.clear()
            QMessageBox.information(self, "Documento Cargado", f"El archivo '{nom_base}' se guardó exitosamente en el expediente digital.")
        except Exception as e:
            QMessageBox.critical(self, "Error al Cargar", f"No se pudo guardar el archivo:\n{e}")

    def cargar_tabla_documentos(self):
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute('''
                SELECT id, tipo_documento, nombre_archivo, fecha_subida, ruta_archivo
                FROM documentos_estudiantes WHERE estudiante_id = ? ORDER BY id DESC
            ''', (self.estudiante_id,))
            rows = c.fetchall()

        self.tabla_docs.setRowCount(len(rows))
        for i, row in enumerate(rows):
            did, tipo, nom, fecha, ruta = row
            self.tabla_docs.setItem(i, 0, QTableWidgetItem(str(did)))
            self.tabla_docs.setItem(i, 1, QTableWidgetItem(tipo))
            self.tabla_docs.setItem(i, 2, QTableWidgetItem(nom))
            self.tabla_docs.setItem(i, 3, QTableWidgetItem(fecha))

            # Botón para abrir el documento
            btn_ver = QPushButton("👁️ Abrir")
            btn_ver.clicked.connect(lambda ch, r_arch=ruta: self.abrir_archivo_digital(r_arch))
            self.tabla_docs.setCellWidget(i, 4, btn_ver)

    def abrir_archivo_digital(self, ruta_relativa):
        ruta_completa = os.path.join(DOCS_DIR, ruta_relativa)
        if os.path.exists(ruta_completa):
            try:
                subprocess.Popen(['xdg-open', ruta_completa])
            except Exception as e:
                QMessageBox.warning(self, "Aviso", f"No se pudo abrir el visor de documentos: {e}")
        else:
            QMessageBox.warning(self, "Archivo no encontrado", "El archivo físico no se localiza en la ruta del servidor.")

    def abrir_carnet_individual(self):
        v = VentanaCarnetizacion(self)
        # Seleccionar estudiante
        v.combo_tipo.setCurrentIndex(0)
        v.txt_buscar.setText(self.in_ci.text().strip())
        v.exec()

    def guardar_expediente_completo(self):
        ci = self.in_ci.text().strip()
        nom = self.in_nombres.text().strip()
        ape = self.in_apellidos.text().strip()

        if not ci or not nom or not ape:
            QMessageBox.warning(self, "Campos Incompletos", "Cédula, Nombres y Apellidos son obligatorios.")
            return

        try:
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute('''
                    UPDATE estudiantes SET
                        cedula=?, nombres=?, apellidos=?, email=?, telefono=?, direccion=?,
                        mencion_id=?, anio=?, seccion=?, estado=?,
                        nombre_representante=?, cedula_representante=?, parentesco_rep=?,
                        telefono_representante=?, email_representante=?, ocupacion_rep=?, direccion_rep=?,
                        conducta_estatus=?, observaciones_conducta=?, en_reposo=?, motivo_reposo=?,
                        fecha_inicio_reposo=?, fecha_fin_reposo=?, tipo_sangre=?, condicion_medica=?,
                        cursos_talleres=?
                    WHERE id=?
                ''', (
                    ci, nom, ape, self.in_email.text().strip(), self.in_tel.text().strip(), self.in_dir.text().strip(),
                    self.in_mencion.currentData(), self.in_anio.currentData(), self.in_seccion.currentText(), self.in_estado.currentText(),
                    self.in_rep_nom.text().strip(), self.in_rep_ci.text().strip(), self.in_rep_paren.currentText(),
                    self.in_rep_tel.text().strip(), self.in_rep_email.text().strip(), self.in_rep_ocup.text().strip(), self.in_rep_dir.text().strip(),
                    self.combo_conducta.currentText(), self.txt_obs_conducta.toPlainText().strip(),
                    1 if self.chk_en_reposo.isChecked() else 0, self.txt_motivo_reposo.text().strip(),
                    self.date_ini_reposo.date().toString("yyyy-MM-dd"), self.date_fin_reposo.date().toString("yyyy-MM-dd"),
                    self.combo_sangre.currentText(), self.txt_condicion_medica.text().strip(),
                    self.txt_cursos.toPlainText().strip(), self.estudiante_id
                ))
                conn.commit()
            QMessageBox.information(self, "Expediente Actualizado", "Los cambios han sido guardados exitosamente en la base de datos institucional.")
        except Exception as e:
            QMessageBox.critical(self, "Error al Guardar", f"Error actualizando expediente:\n{e}")
