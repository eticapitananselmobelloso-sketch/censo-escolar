import sys
import sqlite3
import os
import subprocess
import pandas as pd
from datetime import datetime

# PyQt6 imports
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QPushButton, 
    QTableWidget, QTableWidgetItem, QWidget, QMessageBox, 
    QHBoxLayout, QLabel, QLineEdit, QSplitter, QFrame, QSizePolicy,
    QStackedWidget, QComboBox, QGroupBox, QDialog, QFormLayout,
    QHeaderView, QDateEdit, QTimeEdit, QTextEdit
)
from PyQt6.QtGui import QPixmap, QPainter, QPainterPath, QFont, QColor
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QDate, QTime

from login import LoginWindow
from gestionar_usuarios import VentanaGestionUsuarios
from modulo_carnetizacion import VentanaCarnetizacion
from dialogos_gestion import DialogoEstudiante, DialogoProfesor
from modulo_alumnos_pro import VentanaExpediente360
from visor_comunidad import VentanaDirectorioComunidad

try:
    from procesar_censo import procesar, aprobar_aspirante_y_notificar
except ImportError:
    def procesar(): return False, "No disponible"
    def aprobar_aspirante_y_notificar(*args, **kwargs): return False, "No disponible"

class WorkerThread(QThread):
    finished = pyqtSignal(bool, str)
    def run(self):
        ok, msg = procesar()
        self.finished.emit(ok, msg)

ESTILO_DARK_TECH = """
    QWidget { 
        font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; 
        background-color: #070d1e; 
        color: #f1f5f9; 
    }
    
    /* SIDEBAR TECH */
    QFrame#sidebar { 
        background-color: #0c162d; 
        border-right: 1.5px solid #1a2c4e; 
    }
    
    QPushButton.nav-btn { 
        background-color: transparent; 
        color: #94a3b8; 
        padding: 12px 18px; 
        border: none; 
        border-radius: 8px; 
        font-weight: 700; 
        font-size: 13.5px; 
        margin: 2px 10px; 
        text-align: left; 
    }
    QPushButton.nav-btn:hover { 
        background-color: #152238; 
        color: #f59e0b; 
    }
    QPushButton.nav-btn.active { 
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e3a8a, stop:1 #1e40af); 
        color: #ffffff; 
        border-left: 4px solid #f59e0b;
    }

    /* BOTONES DE ACCIÓN CORPORATIVOS */
    QPushButton.action-btn {
        background: #152238; 
        color: #e2e8f0; 
        padding: 9px 16px; 
        border-radius: 6px;
        font-weight: 700; 
        border: 1px solid #283e60;
    }
    QPushButton.action-btn:hover { 
        background: #1e3a8a; 
        border-color: #3b82f6; 
        color: #ffffff;
    }

    QPushButton.btn-gold {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #d97706, stop:1 #f59e0b); 
        color: #ffffff; 
        padding: 9px 16px; 
        border-radius: 6px;
        font-weight: 800; 
        border: none;
    }
    QPushButton.btn-gold:hover { 
        background: #b45309; 
    }

    QPushButton.btn-green {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #059669, stop:1 #10b981); 
        color: #ffffff; 
        padding: 9px 16px; 
        border-radius: 6px;
        font-weight: 800; 
        border: none;
    }
    QPushButton.btn-green:hover { 
        background: #047857; 
    }

    QPushButton.btn-danger {
        background: #991b1b; 
        color: #ffffff; 
        padding: 9px 16px; 
        border-radius: 6px;
        font-weight: 700; 
        border: 1px solid #ef4444;
    }
    QPushButton.btn-danger:hover { 
        background: #dc2626; 
    }

    /* TABLAS DE ALTA DEFINICIÓN */
    QTableWidget { 
        background-color: #0f1c35; 
        color: #f8fafc; 
        border-radius: 8px; 
        gridline-color: #1e2f4f; 
        border: 1px solid #1a2c4e;
    }
    QHeaderView::section { 
        background-color: #0c162d; 
        color: #f59e0b; 
        padding: 8px; 
        font-weight: 800; 
        border: 1px solid #1a2c4e; 
        font-size: 11.5px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    QTableWidget::item:selected {
        background-color: #1e3a8a;
        color: #ffffff;
    }
    
    /* INPUTS Y SELECTORES */
    QLineEdit, QComboBox, QDateEdit, QTimeEdit, QTextEdit { 
        padding: 8px 14px; 
        border-radius: 6px; 
        border: 1.5px solid #283e60; 
        background-color: #152238; 
        color: #ffffff; 
        font-size: 13px;
    }
    QLineEdit:focus, QComboBox:focus { 
        border: 1.5px solid #f59e0b; 
        background-color: #182844;
    }
    
    QGroupBox { 
        border: 1px solid #1e2f4f; 
        border-radius: 10px; 
        margin-top: 15px; 
        font-weight: 800; 
        color: #f59e0b; 
        padding-top: 18px; 
        background: #0c162d;
    }
    QGroupBox::title { subcontrol-origin: margin; left: 16px; }

    QLabel.stat-number { font-size: 28px; font-weight: 900; color: #ffffff; }
    QLabel.stat-title { font-size: 11px; color: #94a3b8; font-weight: 800; text-transform: uppercase; letter-spacing: 0.5px; }
"""

class PanelControl(QMainWindow):
    def __init__(self, usuario_activo=None):
        super().__init__()
        self.usuario_activo = usuario_activo or {'usuario': 'admin', 'rol': 'Administrador', 'nombre_completo': 'Administrador'}
        self.setWindowTitle(f"E.T.I. Capitán Anselmo Belloso • Plataforma Corporativa [{self.usuario_activo['rol']}: {self.usuario_activo['nombre_completo']}]")
        self.setGeometry(50, 50, 1340, 820)
        self.setStyleSheet(ESTILO_DARK_TECH)
        
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(self.base_dir, 'censo_belloso.db')
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # --- SIDEBAR LATERAL CORPORATIVO ---
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(275)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 22, 12, 18)
        sidebar_layout.setSpacing(5)
        
        # Banderas oficiales de Venezuela y Estado Zulia
        top_flags = QHBoxLayout()
        top_flags.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_flags.setSpacing(8)
        flag_ve = os.path.join(self.base_dir, "img", "maracaibo", "bandera_venezuela.png")
        flag_zu = os.path.join(self.base_dir, "img", "maracaibo", "bandera_zulia.png")
        if os.path.exists(flag_ve):
            l_ve = QLabel()
            l_ve.setPixmap(QPixmap(flag_ve).scaled(26, 17, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            top_flags.addWidget(l_ve)
        l_txt = QLabel("SAN FRANCISCO • ZULIA")
        l_txt.setStyleSheet("font-size: 10px; font-weight: 800; color: #38bdf8; letter-spacing: 0.5px;")
        top_flags.addWidget(l_txt)
        if os.path.exists(flag_zu):
            l_zu = QLabel()
            l_zu.setPixmap(QPixmap(flag_zu).scaled(26, 17, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            top_flags.addWidget(l_zu)
        sidebar_layout.addLayout(top_flags)

        # Logo y Escudo
        self.logo_lbl = QLabel()
        self.logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_path = os.path.join(self.base_dir, "logo.jpg")
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path).scaled(95, 95, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.logo_lbl.setPixmap(self.mask_circle(pix, 95))
        sidebar_layout.addWidget(self.logo_lbl)

        lbl_nombre_inst = QLabel("E.T.I. BELLOSO")
        lbl_nombre_inst.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_nombre_inst.setStyleSheet("font-size: 16px; font-weight: 900; color: #ffffff; margin-top: 6px; letter-spacing: 0.5px;")
        sidebar_layout.addWidget(lbl_nombre_inst)

        # Ficha del Usuario Activo
        perfil_box = QFrame()
        perfil_box.setStyleSheet("background: #152238; border: 1px solid #203554; border-radius: 8px; padding: 6px;")
        v_p = QVBoxLayout(perfil_box)
        v_p.setContentsMargins(8, 6, 8, 6)
        
        lbl_user = QLabel(f"● {self.usuario_activo['nombre_completo']}")
        lbl_user.setStyleSheet("font-size: 12px; font-weight: bold; color: #10b981;")
        lbl_rol = QLabel(f"Rol: {self.usuario_activo['rol']}")
        lbl_rol.setStyleSheet("font-size: 11px; color: #94a3b8;")
        v_p.addWidget(lbl_user)
        v_p.addWidget(lbl_rol)
        sidebar_layout.addWidget(perfil_box)
        sidebar_layout.addSpacing(10)

        # Botones de navegación
        self.nav_buttons = []
        paginas_nav = [
            ("🏠 Panel Ejecutivo / Resumen", 0),
            ("📝 Censo & Admisiones Online", 1),
            ("🎓 Alumnado & Expediente 360", 2),
            ("👨‍🏫 Profesores & Especialistas", 3),
            ("⚙️ 9 Menciones & Pensum", 4),
            ("📅 Horarios y Talleres", 5),
            ("📊 Calificaciones y Lapsos", 6),
            ("👨‍👩‍👧 Directorio Comunidad", -1), # Modal visor
            ("🪪 Carnetización Digital", -2), # Modal carnet
            ("👥 Usuarios y Permisos", -3), # Modal usuarios
            ("📁 Exportar Datos a CSV", -4)
        ]

        for text, index in paginas_nav:
            btn = QPushButton(text)
            btn.setProperty("class", "nav-btn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            if index >= 0:
                btn.clicked.connect(lambda checked, idx=index: self.cambiar_pagina(idx))
            elif index == -1:
                btn.clicked.connect(self.abrir_directorio_comunidad)
            elif index == -2:
                btn.clicked.connect(self.abrir_carnetizacion)
            elif index == -3:
                btn.clicked.connect(self.abrir_gestion_usuarios)
            elif index == -4:
                btn.clicked.connect(self.exportar_general)
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        sidebar_layout.addStretch()

        btn_sync = QPushButton("⚡ Sincronizar Censo Gmail")
        btn_sync.setProperty("class", "btn-gold")
        btn_sync.clicked.connect(self.ejecutar_sincronizacion)
        sidebar_layout.addWidget(btn_sync)

        main_layout.addWidget(sidebar)

        # --- ÁREA CENTRAL DE TRABAJO ---
        self.work_area = QVBoxLayout()
        self.work_area.setContentsMargins(22, 18, 22, 18)
        self.work_area.setSpacing(14)

        # Header Superior
        header_bar = QHBoxLayout()
        self.lbl_titulo_seccion = QLabel("Resumen Ejecutivo y Tablero de Control")
        self.lbl_titulo_seccion.setStyleSheet("font-size: 20px; font-weight: 900; color: #ffffff;")
        header_bar.addWidget(self.lbl_titulo_seccion)
        header_bar.addStretch()

        self.lbl_reloj = QLabel()
        self.lbl_reloj.setStyleSheet("font-size: 13px; color: #94a3b8; font-weight: bold; background: #0c162d; padding: 5px 12px; border-radius: 6px; border: 1px solid #1e2f4f;")
        header_bar.addWidget(self.lbl_reloj)
        self.work_area.addLayout(header_bar)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.actualizar_reloj)
        self.timer.start(1000)
        self.actualizar_reloj()

        # Stack de Pantallas
        self.stack = QStackedWidget()
        self.crear_pantalla_dashboard()
        self.crear_pantalla_censo()
        self.crear_pantalla_estudiantes()
        self.crear_pantalla_profesores()
        self.crear_pantalla_menciones()
        self.crear_pantalla_horarios()
        self.crear_pantalla_notas()

        self.work_area.addWidget(self.stack)
        main_layout.addLayout(self.work_area)

        self.cambiar_pagina(0)

    def mask_circle(self, pixmap, size):
        target = QPixmap(size, size)
        target.fill(Qt.GlobalColor.transparent)
        p = QPainter(target)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        path = QPainterPath()
        path.addEllipse(0, 0, size, size)
        p.setClipPath(path)
        p.drawPixmap(0, 0, pixmap)
        p.end()
        return target

    def actualizar_reloj(self):
        self.lbl_reloj.setText(datetime.now().strftime("📅 %d/%m/%Y   ⏰ %I:%M:%S %p"))

    def cambiar_pagina(self, idx):
        self.stack.setCurrentIndex(idx)
        titulos = [
            "Resumen Ejecutivo y Gestión Institucional E.T.I.",
            "Gestión del Censo Escolar y Admisión (Con Citación al Correo del Representante)",
            "Control Escolar Integral • Expediente 360, Documentos PDF y Conducta",
            "Directorio del Claustro Docente de la Institución (65 Plazas Especialistas)",
            "Pensum Oficial y Oferta Curricular de las 9 Menciones Industriales",
            "Control y Asignación de Horarios Semanales y Talleres",
            "Carga de Calificaciones por Lapso y Notas Definitivas"
        ]
        if idx < len(titulos):
            self.lbl_titulo_seccion.setText(titulos[idx])

        # Actualizar estilo visual activo de botones nav
        for i, b in enumerate(self.nav_buttons[:7]):
            if i == idx:
                b.setProperty("class", "nav-btn active")
            else:
                b.setProperty("class", "nav-btn")
            b.style().unpolish(b)
            b.style().polish(b)

        if idx == 0: self.cargar_datos_dashboard()
        elif idx == 1: self.cargar_datos_censo()
        elif idx == 2: self.cargar_datos_estudiantes()
        elif idx == 3: self.cargar_datos_profesores()
        elif idx == 4: self.cargar_datos_menciones()
        elif idx == 5: self.cargar_datos_horarios()
        elif idx == 6: self.cargar_datos_notas()

    # =========================================================================
    # 1. PANTALLA DASHBOARD CORPORATIVO
    # =========================================================================
    def crear_pantalla_dashboard(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Tarjetas de Indicadores
        kpi_layout = QHBoxLayout()
        self.kpi_estudiantes = self.crear_kpi_card("Estudiantes Registrados", "0", "#2563eb")
        self.kpi_profesores = self.crear_kpi_card("Profesores Activos", "0", "#7c3aed")
        self.kpi_menciones = self.crear_kpi_card("Menciones Industriales", "9", "#d97706")
        self.kpi_censo = self.crear_kpi_card("Aspirantes Censo", "0", "#059669")
        self.kpi_carnets = self.crear_kpi_card("Carnets Emitidos", "0", "#0284c7")

        for c in [self.kpi_estudiantes, self.kpi_profesores, self.kpi_menciones, self.kpi_censo, self.kpi_carnets]:
            kpi_layout.addWidget(c)
        layout.addLayout(kpi_layout)

        # Banner fotográfico panorámico de Maracaibo y el Puente sobre el Lago
        puente_img = os.path.join(self.base_dir, "img", "maracaibo", "puente_urdaneta_maracaibo.jpg")
        if os.path.exists(puente_img):
            banner_frame = QFrame()
            banner_frame.setFixedHeight(75)
            banner_frame.setStyleSheet('''
                QFrame {
                    background-color: #0c162d;
                    border: 1.5px solid #1e2f4f;
                    border-radius: 10px;
                }
            ''')
            h_b = QHBoxLayout(banner_frame)
            h_b.setContentsMargins(15, 8, 15, 8)
            
            lbl_b_img = QLabel()
            pix_b = QPixmap(puente_img).scaled(110, 60, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            lbl_b_img.setPixmap(pix_b)
            lbl_b_img.setStyleSheet("border-radius: 6px; border: 1px solid #38bdf8;")
            h_b.addWidget(lbl_b_img)
            
            v_b_txt = QVBoxLayout()
            v_b_txt.setSpacing(2)
            lbl_b_t = QLabel("VANGUARDIA EDUCATIVA ROBINSONIANA • ESTADO ZULIA, VENEZUELA")
            lbl_b_t.setStyleSheet("font-size: 12.5px; font-weight: 900; color: #f59e0b; letter-spacing: 0.5px;")
            lbl_b_d = QLabel("Sede San Francisco • Formando la generación técnica de relevo del parque industrial y petrolero de la cuenca del Lago.")
            lbl_b_d.setStyleSheet("font-size: 11.5px; color: #cbd5e1;")
            v_b_txt.addWidget(lbl_b_t)
            v_b_txt.addWidget(lbl_b_d)
            h_b.addLayout(v_b_txt)
            h_b.addStretch()
            
            lbl_seal = QLabel("🏛️ FUNDADA 1958")
            lbl_seal.setStyleSheet("font-size: 11px; font-weight: 800; color: #10b981; background: #064e3b; padding: 4px 10px; border-radius: 6px; border: 1px solid #059669;")
            h_b.addWidget(lbl_seal)
            
            layout.addWidget(banner_frame)

        # Tabla de Menciones y Alumnos
        box_men = QGroupBox("📊 Capacidad y Distribución de Especialidades Técnicas (9 Menciones)")
        v_bm = QVBoxLayout(box_men)
        self.tabla_kpi_menciones = QTableWidget()
        self.tabla_kpi_menciones.setColumnCount(5)
        self.tabla_kpi_menciones.setHorizontalHeaderLabels(["CÓDIGO", "MENCIÓN OFICIAL", "ÁREA INDUSTRIAL", "DURACIÓN", "ESTUDIANTES"])
        self.tabla_kpi_menciones.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        v_bm.addWidget(self.tabla_kpi_menciones)
        layout.addWidget(box_men)

        # Accesos Rápidos Inferiores
        h_acc = QHBoxLayout()
        btn_censo = QPushButton("📝 Ver Censo y Citaciones")
        btn_censo.setProperty("class", "action-btn")
        btn_censo.clicked.connect(lambda: self.cambiar_pagina(1))

        btn_comunidad = QPushButton("👨‍👩‍👧 Directorio Docentes & Representantes")
        btn_comunidad.setProperty("class", "action-btn")
        btn_comunidad.clicked.connect(self.abrir_directorio_comunidad)

        btn_carnet = QPushButton("🪪 Módulo de Carnetización QR")
        btn_carnet.setProperty("class", "btn-gold")
        btn_carnet.clicked.connect(self.abrir_carnetizacion)

        h_acc.addWidget(btn_censo)
        h_acc.addWidget(btn_comunidad)
        h_acc.addWidget(btn_carnet)
        layout.addLayout(h_acc)

        self.stack.addWidget(widget)

    def crear_kpi_card(self, titulo, valor, color_borde):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #0c162d; border-radius: 10px; padding: 16px;
                border-left: 6px solid {color_borde}; border-top: 1px solid #1e2f4f;
                border-right: 1px solid #1e2f4f; border-bottom: 1px solid #1e2f4f;
            }}
        """)
        v = QVBoxLayout(card)
        v.setContentsMargins(6, 6, 6, 6)
        lbl_v = QLabel(valor)
        lbl_v.setProperty("class", "stat-number")
        lbl_t = QLabel(titulo)
        lbl_t.setProperty("class", "stat-title")
        v.addWidget(lbl_v)
        v.addWidget(lbl_t)
        card.lbl_val = lbl_v
        return card

    def cargar_datos_dashboard(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                c = conn.cursor()
                c.execute("SELECT count(*) FROM estudiantes")
                self.kpi_estudiantes.lbl_val.setText(str(c.fetchone()[0]))

                c.execute("SELECT count(*) FROM profesores")
                self.kpi_profesores.lbl_val.setText(str(c.fetchone()[0]))

                c.execute("SELECT count(*) FROM menciones")
                self.kpi_menciones.lbl_val.setText(str(c.fetchone()[0]))

                c.execute("SELECT count(*) FROM aspirantes")
                self.kpi_censo.lbl_val.setText(str(c.fetchone()[0]))

                c.execute("SELECT count(*) FROM carnets")
                self.kpi_carnets.lbl_val.setText(str(c.fetchone()[0]))

                c.execute('''
                    SELECT m.codigo, m.nombre, m.area, m.duracion_anios || ' Años', count(e.id) as tot
                    FROM menciones m
                    LEFT JOIN estudiantes e ON m.id = e.mencion_id
                    GROUP BY m.id
                    ORDER BY m.id ASC
                ''')
                rows = c.fetchall()

            self.tabla_kpi_menciones.setRowCount(len(rows))
            for i, row in enumerate(rows):
                for j in range(5):
                    it = QTableWidgetItem(str(row[j]))
                    if j in [0, 3, 4]: it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.tabla_kpi_menciones.setItem(i, j, it)
        except Exception as e:
            print("Error en dashboard:", e)

    # =========================================================================
    # 2. PANTALLA CENSO & ADMISIONES
    # =========================================================================
    def crear_pantalla_censo(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        h_top = QHBoxLayout()
        self.txt_buscar_censo = QLineEdit()
        self.txt_buscar_censo.setPlaceholderText("🔍 Filtrar censo por Cédula, Alumno o Representante...")
        self.txt_buscar_censo.textChanged.connect(self.filtrar_censo)

        self.combo_estado_censo = QComboBox()
        self.combo_estado_censo.addItems(["Todos los Estados", "Pendiente", "Aprobado", "Rechazado"])
        self.combo_estado_censo.currentIndexChanged.connect(self.cargar_datos_censo)

        btn_sync = QPushButton("🔄 Sincronizar Censo Gmail")
        btn_sync.setProperty("class", "btn-gold")
        btn_sync.clicked.connect(self.ejecutar_sincronizacion)

        h_top.addWidget(self.txt_buscar_censo, 2)
        h_top.addWidget(self.combo_estado_censo)
        h_top.addWidget(btn_sync)
        layout.addLayout(h_top)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        self.tabla_censo = QTableWidget()
        self.tabla_censo.itemSelectionChanged.connect(self.mostrar_detalle_censo)
        splitter.addWidget(self.tabla_censo)

        # Panel Lateral Derecho (Fotos & Aprobación)
        panel_d = QWidget()
        panel_d.setFixedWidth(300)
        v_pd = QVBoxLayout(panel_d)

        v_pd.addWidget(QLabel("<b>Foto Representante:</b>"))
        self.lbl_foto_rep_censo = QLabel("Sin foto")
        self.lbl_foto_rep_censo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_foto_rep_censo.setStyleSheet("background: #0c162d; border-radius: 6px; min-height: 120px; border: 1px solid #1e2f4f;")
        v_pd.addWidget(self.lbl_foto_rep_censo)

        v_pd.addWidget(QLabel("<b>Foto Aspirante:</b>"))
        self.lbl_foto_alum_censo = QLabel("Sin foto")
        self.lbl_foto_alum_censo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_foto_alum_censo.setStyleSheet("background: #0c162d; border-radius: 6px; min-height: 120px; border: 1px solid #1e2f4f;")
        v_pd.addWidget(self.lbl_foto_alum_censo)

        self.btn_aprobar_censo = QPushButton("✅ Aprobar Censo & Enviar Cita")
        self.btn_aprobar_censo.setProperty("class", "btn-green")
        self.btn_aprobar_censo.clicked.connect(self.abrir_dialogo_aprobacion)
        v_pd.addWidget(self.btn_aprobar_censo)

        btn_rech = QPushButton("❌ Rechazar Solicitud")
        btn_rech.setProperty("class", "btn-danger")
        btn_rech.clicked.connect(self.rechazar_censo)
        v_pd.addWidget(btn_rech)
        v_pd.addStretch()

        splitter.addWidget(panel_d)
        splitter.setSizes([950, 300])
        layout.addWidget(splitter)

        self.stack.addWidget(widget)

    def cargar_datos_censo(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                est = self.combo_estado_censo.currentText()
                if est == "Todos los Estados":
                    q = "SELECT id, estado_censo, fecha_registro, cedula_alumno, nombre_alumno, apellido_alumno, carrera_cursar, correo_rep, telefono_rep, fecha_cita_inscripcion, hora_cita, notificacion_enviada, foto_rep_url, foto_alumno_url FROM aspirantes ORDER BY id DESC"
                    df = pd.read_sql_query(q, conn)
                else:
                    q = "SELECT id, estado_censo, fecha_registro, cedula_alumno, nombre_alumno, apellido_alumno, carrera_cursar, correo_rep, telefono_rep, fecha_cita_inscripcion, hora_cita, notificacion_enviada, foto_rep_url, foto_alumno_url FROM aspirantes WHERE estado_censo = ? ORDER BY id DESC"
                    df = pd.read_sql_query(q, conn, params=(est,))

            self.tabla_censo.blockSignals(True)
            self.tabla_censo.setRowCount(len(df))
            self.tabla_censo.setColumnCount(len(df.columns))
            self.tabla_censo.setHorizontalHeaderLabels([c.replace("_", " ").upper() for c in df.columns])
            for i in range(len(df)):
                for j in range(len(df.columns)):
                    v = str(df.iloc[i, j]) if df.iloc[i, j] is not None else ""
                    it = QTableWidgetItem(v)
                    if j == 1:
                        if v == "Aprobado": it.setForeground(QColor("#10b981"))
                        elif v == "Pendiente": it.setForeground(QColor("#f59e0b"))
                    self.tabla_censo.setItem(i, j, it)
            self.tabla_censo.blockSignals(False)

            if len(df) > 0: self.tabla_censo.selectRow(0)
        except Exception as e:
            print("Error cargando censo:", e)

    def filtrar_censo(self):
        txt = self.txt_buscar_censo.text().strip().lower()
        for i in range(self.tabla_censo.rowCount()):
            m = False
            for j in [3, 4, 5, 6, 7]:
                it = self.tabla_censo.item(i, j)
                if it and txt in it.text().lower():
                    m = True; break
            self.tabla_censo.setRowHidden(i, not m)

    def mostrar_detalle_censo(self):
        sel = self.tabla_censo.selectedItems()
        if not sel: return
        r = sel[0].row()
        col_r = self.tabla_censo.columnCount() - 2
        col_a = self.tabla_censo.columnCount() - 1
        r_rep = self.tabla_censo.item(r, col_r).text() if self.tabla_censo.item(r, col_r) else ""
        r_alum = self.tabla_censo.item(r, col_a).text() if self.tabla_censo.item(r, col_a) else ""

        for lbl, ruta in [(self.lbl_foto_rep_censo, r_rep), (self.lbl_foto_alum_censo, r_alum)]:
            if ruta:
                p = os.path.join(self.base_dir, ruta) if not os.path.isabs(ruta) else ruta
                if os.path.exists(p):
                    lbl.setPixmap(QPixmap(p).scaled(140, 140, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                    continue
            lbl.setText("Sin foto disponible")

    def abrir_dialogo_aprobacion(self):
        sel = self.tabla_censo.selectedItems()
        if not sel:
            QMessageBox.warning(self, "Selección Requerida", "Por favor seleccione un aspirante primero.")
            return

        row = sel[0].row()
        aid = int(self.tabla_censo.item(row, 0).text())
        nom_al = f"{self.tabla_censo.item(row, 4).text()} {self.tabla_censo.item(row, 5).text()}".strip()
        carrera = self.tabla_censo.item(row, 6).text()
        email_rep = self.tabla_censo.item(row, 7).text()

        diag = QDialog(self)
        diag.setWindowTitle(f"Aprobar y Citar Aspirante: {nom_al}")
        diag.setFixedSize(500, 360)
        diag.setStyleSheet(ESTILO_DARK_TECH)

        v_d = QVBoxLayout(diag)
        lbl_info = QLabel(f"<b>Aspirante:</b> {nom_al}<br><b>Mención:</b> {carrera}<br><b>Correo Representante:</b> {email_rep}")
        lbl_info.setStyleSheet("background: #0c162d; padding: 12px; border-radius: 8px; border: 1px solid #1e2f4f;")
        v_d.addWidget(lbl_info)

        form = QFormLayout()
        date_edit = QDateEdit()
        date_edit.setCalendarPopup(True)
        date_edit.setDate(QDate.currentDate().addDays(3))
        form.addRow("Fecha de Citación Formal:", date_edit)

        time_edit = QTimeEdit()
        time_edit.setTime(QTime(8, 30))
        form.addRow("Hora de la Cita:", time_edit)

        txt_obs = QTextEdit()
        txt_obs.setPlaceholderText("Observaciones (recaudos a consignar)...")
        txt_obs.setMaximumHeight(70)
        form.addRow("Observaciones:", txt_obs)

        v_d.addLayout(form)

        h_b = QHBoxLayout()
        btn_enviar = QPushButton("📧 Confirmar y Enviar Notificación")
        btn_enviar.setProperty("class", "btn-green")
        btn_canc = QPushButton("Cancelar")
        btn_canc.setProperty("class", "action-btn")
        btn_canc.clicked.connect(diag.reject)

        def ejecutar():
            btn_enviar.setEnabled(False)
            btn_enviar.setText("Enviando citación...")
            QApplication.processEvents()

            ok, m = aprobar_aspirante_y_notificar(
                aid, date_edit.date().toString("dd/MM/yyyy"), time_edit.time().toString("hh:mm AP"), txt_obs.toPlainText().strip()
            )
            diag.accept()
            self.cargar_datos_censo()
            QMessageBox.information(self, "Resultado de Admisión", m)

        btn_enviar.clicked.connect(ejecutar)
        h_b.addWidget(btn_enviar)
        h_b.addWidget(btn_canc)
        v_d.addLayout(h_b)

        diag.exec()

    def rechazar_censo(self):
        sel = self.tabla_censo.selectedItems()
        if not sel: return
        aid = int(self.tabla_censo.item(sel[0].row(), 0).text())
        if QMessageBox.question(self, "Confirmar Rechazo", "¿Marcar como Rechazada la solicitud?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("UPDATE aspirantes SET estado_censo = 'Rechazado' WHERE id = ?", (aid,))
            self.cargar_datos_censo()

    def ejecutar_sincronizacion(self):
        QMessageBox.information(self, "Sincronizando", "Conectando al servidor IMAP de Gmail para descargar solicitudes...")
        self.worker = WorkerThread()
        self.worker.finished.connect(self.fin_sincronizacion)
        self.worker.start()

    def fin_sincronizacion(self, ok, msg):
        self.cargar_datos_censo()
        self.cargar_datos_dashboard()
        QMessageBox.information(self, "Sincronización Censo", msg)

    # =========================================================================
    # 3. PANTALLA ESTUDIANTES & EXPEDIENTE 360
    # =========================================================================
    def crear_pantalla_estudiantes(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Barra Superior de Control
        h_top = QHBoxLayout()
        self.txt_buscar_est = QLineEdit()
        self.txt_buscar_est.setPlaceholderText("🔍 Filtrar por Cédula, Nombres, Apellidos o Representante...")
        self.txt_buscar_est.textChanged.connect(self.filtrar_estudiantes)

        self.combo_filtro_mencion_est = QComboBox()
        self.combo_filtro_mencion_est.addItem("Todas las Menciones", None)
        self.combo_filtro_anio_est = QComboBox()
        self.combo_filtro_anio_est.addItem("Todos los Años", 0)
        for a in range(1, 7): self.combo_filtro_anio_est.addItem(f"{a}° Año", a)

        self.combo_filtro_mencion_est.currentIndexChanged.connect(self.cargar_datos_estudiantes)
        self.combo_filtro_anio_est.currentIndexChanged.connect(self.cargar_datos_estudiantes)

        btn_nuevo_est = QPushButton("➕ Registrar Nuevo Estudiante")
        btn_nuevo_est.setProperty("class", "btn-green")
        btn_nuevo_est.clicked.connect(self.abrir_nuevo_estudiante)

        btn_expediente = QPushButton("📂 Abrir Expediente 360°")
        btn_expediente.setProperty("class", "btn-gold")
        btn_expediente.clicked.connect(self.abrir_expediente_seleccionado)

        h_top.addWidget(self.txt_buscar_est, 2)
        h_top.addWidget(self.combo_filtro_mencion_est)
        h_top.addWidget(self.combo_filtro_anio_est)
        h_top.addWidget(btn_nuevo_est)
        h_top.addWidget(btn_expediente)
        layout.addLayout(h_top)

        # Tabla de Alumnos
        self.tabla_estudiantes = QTableWidget()
        self.tabla_estudiantes.doubleClicked.connect(self.abrir_expediente_seleccionado)
        layout.addWidget(self.tabla_estudiantes)

        # Acciones inferiores
        h_bot = QHBoxLayout()
        btn_edit = QPushButton("✏️ Modificar Estudiante")
        btn_edit.setProperty("class", "action-btn")
        btn_edit.clicked.connect(self.modificar_estudiante_seleccionado)

        btn_carnet = QPushButton("🪪 Emitir Carnet de Alumno")
        btn_carnet.setProperty("class", "btn-gold")
        btn_carnet.clicked.connect(self.abrir_carnetizacion)

        btn_elim = QPushButton("🗑️ Eliminar Estudiante")
        btn_elim.setProperty("class", "btn-danger")
        btn_elim.clicked.connect(self.eliminar_estudiante_seleccionado)

        h_bot.addWidget(btn_edit)
        h_bot.addWidget(btn_carnet)
        h_bot.addWidget(btn_elim)
        h_bot.addStretch()
        layout.addLayout(h_bot)

        # Cargar menciones en combo
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            for row in c.execute("SELECT id, nombre FROM menciones ORDER BY id"):
                self.combo_filtro_mencion_est.addItem(row[1], row[0])

        self.stack.addWidget(widget)

    def cargar_datos_estudiantes(self):
        try:
            mid = self.combo_filtro_mencion_est.currentData()
            anio = self.combo_filtro_anio_est.currentData()
            where = []
            params = []
            if mid:
                where.append("e.mencion_id = ?")
                params.append(mid)
            if anio and anio > 0:
                where.append("e.anio = ?")
                params.append(anio)
            clausula = ("WHERE " + " AND ".join(where)) if where else ""

            with sqlite3.connect(self.db_path) as conn:
                q = f'''
                    SELECT e.id, e.cedula, e.nombres || ' ' || e.apellidos as alumno,
                           m.nombre as mencion, e.anio || '° ' || e.seccion as grado,
                           e.nombre_representante, e.telefono_representante,
                           CASE WHEN e.en_reposo = 1 THEN '🩺 REPOSO' ELSE e.estado END as estado_escolar,
                           coalesce(e.conducta_estatus, 'Excelente') as conducta
                    FROM estudiantes e
                    JOIN menciones m ON e.mencion_id = m.id
                    {clausula}
                    ORDER BY e.id ASC
                '''
                df = pd.read_sql_query(q, conn, params=params)

            self.tabla_estudiantes.blockSignals(True)
            self.tabla_estudiantes.setRowCount(len(df))
            self.tabla_estudiantes.setColumnCount(len(df.columns))
            self.tabla_estudiantes.setHorizontalHeaderLabels([c.replace("_", " ").upper() for c in df.columns])
            self.tabla_estudiantes.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

            for i in range(len(df)):
                for j in range(len(df.columns)):
                    v = str(df.iloc[i, j]) if df.iloc[i, j] is not None else ""
                    it = QTableWidgetItem(v)
                    if j == 7 and "REPOSO" in v:
                        it.setForeground(QColor("#f59e0b"))
                    self.tabla_estudiantes.setItem(i, j, it)

            self.tabla_estudiantes.blockSignals(False)
        except Exception as e:
            print("Error cargando estudiantes:", e)

    def filtrar_estudiantes(self):
        txt = self.txt_buscar_est.text().strip().lower()
        for i in range(self.tabla_estudiantes.rowCount()):
            m = False
            for j in [1, 2, 3, 5, 6]:
                it = self.tabla_estudiantes.item(i, j)
                if it and txt in it.text().lower():
                    m = True; break
            self.tabla_estudiantes.setRowHidden(i, not m)

    def abrir_nuevo_estudiante(self):
        d = DialogoEstudiante(self)
        if d.exec():
            self.cargar_datos_estudiantes()
            self.cargar_datos_dashboard()

    def modificar_estudiante_seleccionado(self):
        sel = self.tabla_estudiantes.selectedItems()
        if not sel:
            QMessageBox.warning(self, "Aviso", "Por favor seleccione un estudiante de la tabla.")
            return
        eid = int(self.tabla_estudiantes.item(sel[0].row(), 0).text())
        d = DialogoEstudiante(self, estudiante_id=eid)
        if d.exec():
            self.cargar_datos_estudiantes()

    def abrir_expediente_seleccionado(self):
        sel = self.tabla_estudiantes.selectedItems()
        if not sel:
            QMessageBox.warning(self, "Aviso", "Por favor seleccione un estudiante para abrir su expediente 360°.")
            return
        eid = int(self.tabla_estudiantes.item(sel[0].row(), 0).text())
        exp = VentanaExpediente360(eid, self)
        exp.exec()
        self.cargar_datos_estudiantes()

    def eliminar_estudiante_seleccionado(self):
        sel = self.tabla_estudiantes.selectedItems()
        if not sel: return
        eid = int(self.tabla_estudiantes.item(sel[0].row(), 0).text())
        nom = self.tabla_estudiantes.item(sel[0].row(), 2).text()
        if QMessageBox.question(self, "Confirmar Baja", f"¿Está seguro de eliminar al estudiante {nom} de la base de datos?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM estudiantes WHERE id = ?", (eid,))
            self.cargar_datos_estudiantes()
            self.cargar_datos_dashboard()

    # =========================================================================
    # 4. PANTALLA PROFESORES
    # =========================================================================
    def crear_pantalla_profesores(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        h_top = QHBoxLayout()
        self.txt_buscar_prof = QLineEdit()
        self.txt_buscar_prof.setPlaceholderText("🔍 Filtrar docente por Cédula, Nombre, Título o Especialidad...")
        self.txt_buscar_prof.textChanged.connect(self.filtrar_profesores)

        btn_nuevo_prof = QPushButton("➕ Registrar Nuevo Docente")
        btn_nuevo_prof.setProperty("class", "btn-green")
        btn_nuevo_prof.clicked.connect(self.abrir_nuevo_profesor)

        btn_carnet_prof = QPushButton("🪪 Emitir Carnet Docente")
        btn_carnet_prof.setProperty("class", "btn-gold")
        btn_carnet_prof.clicked.connect(self.abrir_carnetizacion)

        h_top.addWidget(self.txt_buscar_prof, 2)
        h_top.addWidget(btn_nuevo_prof)
        h_top.addWidget(btn_carnet_prof)
        layout.addLayout(h_top)

        self.tabla_profesores = QTableWidget()
        layout.addWidget(self.tabla_profesores)

        h_bot = QHBoxLayout()
        btn_edit = QPushButton("✏️ Modificar Docente")
        btn_edit.setProperty("class", "action-btn")
        btn_edit.clicked.connect(self.modificar_profesor_seleccionado)

        btn_elim = QPushButton("🗑️ Eliminar Docente")
        btn_elim.setProperty("class", "btn-danger")
        btn_elim.clicked.connect(self.eliminar_profesor_seleccionado)

        h_bot.addWidget(btn_edit)
        h_bot.addWidget(btn_elim)
        h_bot.addStretch()
        layout.addLayout(h_bot)

        self.stack.addWidget(widget)

    def cargar_datos_profesores(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                q = '''
                    SELECT p.id, p.cedula, p.nombres || ' ' || p.apellidos as docente,
                           p.email, p.telefono, p.titulo, p.especialidad,
                           coalesce(m.nombre, 'Talleres Básicos') as mencion,
                           CASE WHEN p.en_reposo = 1 THEN '🩺 REPOSO' ELSE p.estado END as estado_prof
                    FROM profesores p
                    LEFT JOIN menciones m ON p.mencion_id = m.id
                    ORDER BY p.id ASC
                '''
                df = pd.read_sql_query(q, conn)

            self.tabla_profesores.blockSignals(True)
            self.tabla_profesores.setRowCount(len(df))
            self.tabla_profesores.setColumnCount(len(df.columns))
            self.tabla_profesores.setHorizontalHeaderLabels([c.replace("_", " ").upper() for c in df.columns])
            self.tabla_profesores.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

            for i in range(len(df)):
                for j in range(len(df.columns)):
                    self.tabla_profesores.setItem(i, j, QTableWidgetItem(str(df.iloc[i, j])))

            self.tabla_profesores.blockSignals(False)
        except Exception as e:
            print("Error cargando profesores:", e)

    def filtrar_profesores(self):
        txt = self.txt_buscar_prof.text().strip().lower()
        for i in range(self.tabla_profesores.rowCount()):
            m = False
            for j in [1, 2, 3, 5, 6, 7]:
                it = self.tabla_profesores.item(i, j)
                if it and txt in it.text().lower():
                    m = True; break
            self.tabla_profesores.setRowHidden(i, not m)

    def abrir_nuevo_profesor(self):
        d = DialogoProfesor(self)
        if d.exec():
            self.cargar_datos_profesores()
            self.cargar_datos_dashboard()

    def modificar_profesor_seleccionado(self):
        sel = self.tabla_profesores.selectedItems()
        if not sel:
            QMessageBox.warning(self, "Aviso", "Por favor seleccione un docente de la tabla.")
            return
        pid = int(self.tabla_profesores.item(sel[0].row(), 0).text())
        d = DialogoProfesor(self, profesor_id=pid)
        if d.exec():
            self.cargar_datos_profesores()

    def eliminar_profesor_seleccionado(self):
        sel = self.tabla_profesores.selectedItems()
        if not sel: return
        pid = int(self.tabla_profesores.item(sel[0].row(), 0).text())
        nom = self.tabla_profesores.item(sel[0].row(), 2).text()
        if QMessageBox.question(self, "Confirmar Baja", f"¿Eliminar al profesor {nom} de la base de datos?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM profesores WHERE id = ?", (pid,))
            self.cargar_datos_profesores()
            self.cargar_datos_dashboard()

    # =========================================================================
    # 5. PANTALLA MENCIONES & PENSUM
    # =========================================================================
    def crear_pantalla_menciones(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        splitter = QSplitter(Qt.Orientation.Vertical)

        box_m = QGroupBox("🏛️ Las 9 Menciones Oficiales de la E.T.I. Capitán Anselmo Belloso")
        v_m = QVBoxLayout(box_m)
        self.tabla_menciones = QTableWidget()
        self.tabla_menciones.itemSelectionChanged.connect(self.cargar_pensum_mencion)
        v_m.addWidget(self.tabla_menciones)
        splitter.addWidget(box_m)

        box_p = QGroupBox("📚 Pensum y Cátedras de la Mención Seleccionada")
        v_p = QVBoxLayout(box_p)
        self.tabla_pensum = QTableWidget()
        v_p.addWidget(self.tabla_pensum)
        splitter.addWidget(box_p)

        splitter.setSizes([320, 420])
        layout.addWidget(splitter)
        self.stack.addWidget(widget)

    def cargar_datos_menciones(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                df = pd.read_sql_query("SELECT id, codigo, nombre, area, duracion_anios || ' Años' as duracion, jefe_mencion FROM menciones ORDER BY id ASC", conn)
            self.tabla_menciones.blockSignals(True)
            self.tabla_menciones.setRowCount(len(df))
            self.tabla_menciones.setColumnCount(len(df.columns))
            self.tabla_menciones.setHorizontalHeaderLabels(["ID", "CÓDIGO", "MENCIÓN OFICIAL", "ÁREA", "DURACIÓN", "COORDINACIÓN"])
            self.tabla_menciones.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            for i in range(len(df)):
                for j in range(len(df.columns)):
                    self.tabla_menciones.setItem(i, j, QTableWidgetItem(str(df.iloc[i, j])))
            self.tabla_menciones.blockSignals(False)
            if len(df) > 0: self.tabla_menciones.selectRow(0)
        except Exception as e:
            print("Error cargando menciones:", e)

    def cargar_pensum_mencion(self):
        sel = self.tabla_menciones.selectedItems()
        if not sel: return
        mid = int(self.tabla_menciones.item(sel[0].row(), 0).text())
        try:
            with sqlite3.connect(self.db_path) as conn:
                df = pd.read_sql_query("SELECT codigo, nombre, anio || '° Año' as curso, horas_semanales, tipo FROM catedras WHERE mencion_id = ? ORDER BY anio, codigo", conn, params=(mid,))
            self.tabla_pensum.setRowCount(len(df))
            self.tabla_pensum.setColumnCount(len(df.columns))
            self.tabla_pensum.setHorizontalHeaderLabels(["CÓDIGO", "CÁTEDRA / ASIGNATURA", "AÑO", "HORAS/SEM", "MODALIDAD"])
            self.tabla_pensum.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            for i in range(len(df)):
                for j in range(len(df.columns)):
                    self.tabla_pensum.setItem(i, j, QTableWidgetItem(str(df.iloc[i, j])))
        except Exception as e:
            print("Error cargando pensum:", e)

    # =========================================================================
    # 6. PANTALLA HORARIOS
    # =========================================================================
    def crear_pantalla_horarios(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        h_fil = QHBoxLayout()
        self.combo_hor_dia = QComboBox()
        self.combo_hor_dia.addItems(["Todos los Días", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes"])
        self.combo_hor_dia.currentIndexChanged.connect(self.cargar_datos_horarios)

        h_fil.addWidget(QLabel("Filtrar por Día de la Semana:"))
        h_fil.addWidget(self.combo_hor_dia)
        h_fil.addStretch()
        layout.addLayout(h_fil)

        self.tabla_horarios = QTableWidget()
        layout.addWidget(self.tabla_horarios)
        self.stack.addWidget(widget)

    def cargar_datos_horarios(self):
        try:
            dia = self.combo_hor_dia.currentText()
            where = "WHERE h.dia_semana = ?" if dia != "Todos los Días" else ""
            params = (dia,) if dia != "Todos los Días" else ()
            with sqlite3.connect(self.db_path) as conn:
                q = f'''
                    SELECT h.id, m.nombre as mencion, c.nombre as materia, p.nombres || ' ' || p.apellidos as profesor,
                           h.anio || '° ' || h.seccion as seccion, h.dia_semana, h.hora_inicio || ' - ' || h.hora_fin as horario, h.aula_taller
                    FROM horarios h
                    JOIN menciones m ON h.mencion_id = m.id
                    JOIN catedras c ON h.catedra_id = c.id
                    JOIN profesores p ON h.profesor_id = p.id
                    {where}
                    ORDER BY h.id ASC
                '''
                df = pd.read_sql_query(q, conn, params=params)

            self.tabla_horarios.setRowCount(len(df))
            self.tabla_horarios.setColumnCount(len(df.columns))
            self.tabla_horarios.setHorizontalHeaderLabels([c.replace("_", " ").upper() for c in df.columns])
            self.tabla_horarios.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            for i in range(len(df)):
                for j in range(len(df.columns)):
                    self.tabla_horarios.setItem(i, j, QTableWidgetItem(str(df.iloc[i, j])))
        except Exception as e:
            print("Error cargando horarios:", e)

    # =========================================================================
    # 7. PANTALLA CALIFICACIONES & NOTAS
    # =========================================================================
    def crear_pantalla_notas(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        h_top = QHBoxLayout()
        self.txt_buscar_notas = QLineEdit()
        self.txt_buscar_notas.setPlaceholderText("🔍 Filtrar por Cédula, Alumno o Cátedra en Calificaciones...")
        self.txt_buscar_notas.textChanged.connect(self.filtrar_notas)

        btn_ir_exp = QPushButton("📂 Abrir Expediente de Alumno")
        btn_ir_exp.setProperty("class", "btn-gold")
        btn_ir_exp.clicked.connect(self.abrir_expediente_desde_notas)

        h_top.addWidget(self.txt_buscar_notas, 2)
        h_top.addWidget(btn_ir_exp)
        layout.addLayout(h_top)

        self.tabla_notas = QTableWidget()
        layout.addWidget(self.tabla_notas)
        self.stack.addWidget(widget)

    def cargar_datos_notas(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                q = '''
                    SELECT n.id, n.estudiante_id, e.cedula, e.nombres || ' ' || e.apellidos as alumno,
                           c.nombre as catedra, n.lapso_1, n.lapso_2, n.lapso_3, n.nota_definitiva, n.periodo_escolar
                    FROM notas n
                    JOIN estudiantes e ON n.estudiante_id = e.id
                    JOIN catedras c ON n.catedra_id = c.id
                    ORDER BY n.id ASC
                '''
                df = pd.read_sql_query(q, conn)

            self.tabla_notas.blockSignals(True)
            self.tabla_notas.setRowCount(len(df))
            self.tabla_notas.setColumnCount(len(df.columns))
            self.tabla_notas.setHorizontalHeaderLabels([c.replace("_", " ").upper() for c in df.columns])
            self.tabla_notas.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

            for i in range(len(df)):
                for j in range(len(df.columns)):
                    self.tabla_notas.setItem(i, j, QTableWidgetItem(str(df.iloc[i, j])))

            self.tabla_notas.blockSignals(False)
        except Exception as e:
            print("Error cargando notas:", e)

    def filtrar_notas(self):
        txt = self.txt_buscar_notas.text().strip().lower()
        for i in range(self.tabla_notas.rowCount()):
            m = False
            for j in [2, 3, 4]:
                it = self.tabla_notas.item(i, j)
                if it and txt in it.text().lower():
                    m = True; break
            self.tabla_notas.setRowHidden(i, not m)

    def abrir_expediente_desde_notas(self):
        sel = self.tabla_notas.selectedItems()
        if not sel:
            QMessageBox.warning(self, "Aviso", "Por favor seleccione una calificación para abrir el expediente del estudiante.")
            return
        eid = int(self.tabla_notas.item(sel[0].row(), 1).text())
        exp = VentanaExpediente360(eid, self)
        exp.exec()
        self.cargar_datos_notas()

    # =========================================================================
    # MODALES Y ACCIONES GENERALES
    # =========================================================================
    def abrir_directorio_comunidad(self):
        v = VentanaDirectorioComunidad(parent=self)
        v.exec()
        self.cargar_datos_dashboard()

    def abrir_carnetizacion(self):
        v = VentanaCarnetizacion(self)
        v.exec()
        self.cargar_datos_dashboard()

    def abrir_gestion_usuarios(self):
        if self.usuario_activo.get('rol') not in ['Administrador', 'Control de Estudio', 'Directivo']:
            QMessageBox.warning(self, "Acceso Restringido", "Solo el personal Directivo o Control de Estudio puede gestionar usuarios.")
            return
        v = VentanaGestionUsuarios(self.db_path)
        v.exec()

    def exportar_general(self):
        try:
            exp_dir = os.path.join(self.base_dir, "exportaciones_censo")
            os.makedirs(exp_dir, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            ruta = os.path.join(exp_dir, f"exportacion_general_{ts}.csv")
            with sqlite3.connect(self.db_path) as conn:
                df = pd.read_sql_query("SELECT * FROM estudiantes", conn)
            df.to_csv(ruta, sep=";", index=False, encoding="utf-8-sig")
            QMessageBox.information(self, "Exportación Exitosa", f"Datos de estudiantes exportados correctamente en:\n{ruta}")
        except Exception as e:
            QMessageBox.critical(self, "Error al Exportar", str(e))

from splash_screen import SplashScreen

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    splash = SplashScreen()
    login = LoginWindow()
    
    splash.iniciar_y_cerrar(login)
    
    def abrir_panel_principal():
        global ventana_principal
        ventana_principal = PanelControl(usuario_activo=login.usuario_activo)
        ventana_principal.show()
    
    login.accepted.connect(abrir_panel_principal)
    sys.exit(app.exec())
