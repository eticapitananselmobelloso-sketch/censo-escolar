import os
import sqlite3
import subprocess
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QComboBox, QTableWidget, QTableWidgetItem, 
    QMessageBox, QGroupBox, QHeaderView, QSplitter, QFrame
)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt

from dialogos_gestion import DialogoProfesor
from modulo_alumnos_pro import VentanaExpediente360
from modulo_carnetizacion import VentanaCarnetizacion

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "censo_belloso.db")

ESTILO_COMUNIDAD = """
    QDialog {
        background-color: #0b1329;
        color: #f8fafc;
        font-family: 'Segoe UI', system-ui, sans-serif;
    }
    QGroupBox {
        border: 1px solid #203554;
        border-radius: 8px;
        margin-top: 12px;
        font-weight: bold;
        color: #f59e0b;
        padding-top: 15px;
    }
    QGroupBox::title { subcontrol-origin: margin; left: 15px; }
    QLabel { color: #cbd5e1; font-size: 13px; font-weight: 600; }
    QLineEdit, QComboBox {
        background-color: #152238;
        color: #ffffff;
        border: 1.5px solid #283e60;
        border-radius: 6px;
        padding: 8px 12px;
        font-size: 13px;
    }
    QLineEdit:focus, QComboBox:focus {
        border: 1.5px solid #f59e0b;
        background-color: #1a2a47;
    }
    QPushButton {
        background: #1e3a8a;
        color: #ffffff;
        border-radius: 6px;
        padding: 9px 15px;
        font-weight: bold;
        border: 1px solid #3b82f6;
    }
    QPushButton:hover { background: #2563eb; }
    QPushButton#btnGold {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #d97706, stop:1 #f59e0b);
        border: none;
    }
    QPushButton#btnGold:hover { background: #b45309; }
    QPushButton#btnGreen {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #059669, stop:1 #10b981);
        border: none;
    }
    QPushButton#btnGreen:hover { background: #047857; }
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
"""

class VentanaDirectorioComunidad(QDialog):
    """
    Panel unificado para consultar con búsqueda multicriterio a:
    1) Docentes / Profesores (con especialidad, estatus de reposo y contacto)
    2) Representantes Legales (vinculados directamente a sus representados)
    """
    def __init__(self, tab_inicial="profesores", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Directorio Institucional • Docentes y Representantes ETI Belloso")
        self.resize(1100, 680)
        self.setStyleSheet(ESTILO_COMUNIDAD)

        main_layout = QVBoxLayout(self)

        # Barra de Selección Superior
        box_filtro = QGroupBox("🔍 Búsqueda Multicriterio")
        f_layout = QHBoxLayout(box_filtro)

        self.combo_vista = QComboBox()
        self.combo_vista.addItems(["👨‍🏫 Directorio de Docentes / Profesores", "👨‍👩‍👧 Directorio de Padres y Representantes"])
        if tab_inicial == "representantes":
            self.combo_vista.setCurrentIndex(1)
        self.combo_vista.currentIndexChanged.connect(self.cambiar_vista)

        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("Filtrar por Cédula, Nombres, Teléfono, Mención o Estudiante...")
        self.txt_buscar.textChanged.connect(self.filtrar_tabla)

        self.combo_mencion = QComboBox()
        self.combo_mencion.addItem("Todas las Menciones", None)
        self.combo_mencion.currentIndexChanged.connect(self.cargar_datos)

        f_layout.addWidget(self.combo_vista)
        f_layout.addWidget(self.txt_buscar, 2)
        f_layout.addWidget(self.combo_mencion)
        main_layout.addWidget(box_filtro)

        # Tabla Central
        self.tabla = QTableWidget()
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        main_layout.addWidget(self.tabla)

        # Botonera Inferior
        h_acciones = QHBoxLayout()
        self.btn_nuevo = QPushButton("➕ Registrar Nuevo Docente")
        self.btn_nuevo.setObjectName("btnGreen")
        self.btn_nuevo.clicked.connect(self.accion_nuevo)

        self.btn_carnet = QPushButton("🪪 Emitir Carnet Institucional")
        self.btn_carnet.setObjectName("btnGold")
        self.btn_carnet.clicked.connect(self.accion_carnet)

        self.btn_expediente = QPushButton("📂 Abrir Expediente de Alumno")
        self.btn_expediente.clicked.connect(self.accion_expediente)

        btn_cerrar = QPushButton("Cerrar")
        btn_cerrar.clicked.connect(self.accept)

        h_acciones.addWidget(self.btn_nuevo)
        h_acciones.addWidget(self.btn_carnet)
        h_acciones.addWidget(self.btn_expediente)
        h_acciones.addStretch()
        h_acciones.addWidget(btn_cerrar)
        main_layout.addLayout(h_acciones)

        self.cargar_menciones()
        self.cargar_datos()

    def cargar_menciones(self):
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            for mid, mnom in c.execute("SELECT id, nombre FROM menciones ORDER BY id"):
                self.combo_mencion.addItem(mnom, mid)

    def cambiar_vista(self):
        es_prof = self.combo_vista.currentIndex() == 0
        self.btn_nuevo.setVisible(es_prof)
        self.btn_carnet.setVisible(es_prof)
        self.btn_expediente.setVisible(not es_prof)
        self.cargar_datos()

    def cargar_datos(self):
        es_prof = self.combo_vista.currentIndex() == 0
        mid = self.combo_mencion.currentData()

        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()

            if es_prof:
                where = "WHERE p.mencion_id = ?" if mid else ""
                params = (mid,) if mid else ()
                query = f'''
                    SELECT p.id, p.cedula, p.nombres || ' ' || p.apellidos as nombre,
                           coalesce(m.nombre, 'Talleres Básicos') as mencion,
                           p.titulo, p.especialidad, p.telefono, p.email,
                           CASE WHEN p.en_reposo = 1 THEN '🩺 EN REPOSO' ELSE p.estado END as estado_prof
                    FROM profesores p
                    LEFT JOIN menciones m ON p.mencion_id = m.id
                    {where}
                    ORDER BY p.id ASC
                '''
                c.execute(query, params)
                rows = c.fetchall()
                headers = ["ID", "CÉDULA", "DOCENTE", "MENCIÓN", "TÍTULO", "ESPECIALIDAD", "TELÉFONO", "CORREO", "ESTATUS"]
            else:
                where = "WHERE e.mencion_id = ?" if mid else ""
                params = (mid,) if mid else ()
                query = f'''
                    SELECT e.id, coalesce(e.cedula_representante, 'N/A'),
                           coalesce(e.nombre_representante, 'Sin Asignar'),
                           coalesce(e.parentesco_rep, 'Madre/Padre'),
                           coalesce(e.telefono_representante, 'N/A'),
                           coalesce(e.email_representante, 'N/A'),
                           e.nombres || ' ' || e.apellidos as estudiante,
                           e.cedula as ci_estudiante,
                           m.nombre as mencion,
                           e.anio || '° ' || e.seccion as grado
                    FROM estudiantes e
                    JOIN menciones m ON e.mencion_id = m.id
                    {where}
                    ORDER BY e.id ASC
                '''
                c.execute(query, params)
                rows = c.fetchall()
                headers = ["ID ALUMNO", "C.I. REP", "REPRESENTANTE LEGAL", "PARENTESCO", "TELÉFONO", "CORREO", "ESTUDIANTE", "C.I. ALUMNO", "MENCIÓN", "AÑO"]

        self.tabla.blockSignals(True)
        self.tabla.setRowCount(len(rows))
        self.tabla.setColumnCount(len(headers))
        self.tabla.setHorizontalHeaderLabels(headers)

        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                it = QTableWidgetItem(str(val or ""))
                if es_prof and j == 8 and "REPOSO" in str(val):
                    it.setForeground(QColor("#f59e0b"))
                    it.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                self.tabla.setItem(i, j, it)

        self.tabla.blockSignals(False)

    def filtrar_tabla(self):
        txt = self.txt_buscar.text().strip().lower()
        for i in range(self.tabla.rowCount()):
            match = False
            for j in range(self.tabla.columnCount()):
                it = self.tabla.item(i, j)
                if it and txt in it.text().lower():
                    match = True
                    break
            self.tabla.setRowHidden(i, not match)

    def accion_nuevo(self):
        d = DialogoProfesor(self)
        if d.exec():
            self.cargar_datos()

    def accion_carnet(self):
        sel = self.tabla.selectedItems()
        v = VentanaCarnetizacion(self)
        v.combo_tipo.setCurrentIndex(1) # Profesores
        if sel:
            ci = self.tabla.item(sel[0].row(), 1).text()
            v.txt_buscar.setText(ci)
        v.exec()

    def accion_expediente(self):
        sel = self.tabla.selectedItems()
        if not sel:
            QMessageBox.warning(self, "Aviso", "Por favor seleccione una fila para abrir el expediente del estudiante.")
            return
        eid = int(self.tabla.item(sel[0].row(), 0).text())
        exp = VentanaExpediente360(eid, self)
        exp.exec()
        self.cargar_datos()
