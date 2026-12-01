import sqlite3
import os
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QLineEdit, QPushButton, 
                             QLabel, QMessageBox, QHBoxLayout, QFrame, QGraphicsDropShadowEffect)
from PyQt6.QtGui import QPixmap, QFont, QColor
from PyQt6.QtCore import Qt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "censo_belloso.db")

class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Acceso Institucional Seguro • E.T.I. Capitán Anselmo Belloso")
        self.setFixedSize(440, 560)
        self.usuario_activo = None
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowSystemMenuHint)
        
        self.setStyleSheet("""
            QDialog {
                background-color: #0b1329;
                font-family: 'Segoe UI', system-ui, sans-serif;
            }
            QFrame#cardLogin {
                background-color: #152238;
                border: 1px solid #203554;
                border-radius: 16px;
                padding: 25px;
            }
            QLabel.title {
                color: #ffffff;
                font-size: 19px;
                font-weight: 800;
                letter-spacing: -0.3px;
            }
            QLabel.subtitle {
                color: #94a3b8;
                font-size: 12px;
                font-weight: 500;
                margin-bottom: 15px;
            }
            QLabel.field-label {
                color: #cbd5e1;
                font-size: 12.5px;
                font-weight: 700;
                margin-bottom: 4px;
            }
            QLineEdit {
                background-color: #0b1329;
                color: #ffffff;
                border: 1.5px solid #283e60;
                border-radius: 8px;
                padding: 12px 14px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1.5px solid #f59e0b;
                background-color: #0d1833;
            }
            QPushButton#btnLogin {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #d97706, stop:1 #f59e0b);
                color: #ffffff;
                border: none;
                border-radius: 8px;
                padding: 13px;
                font-weight: 800;
                font-size: 14.5px;
                letter-spacing: 0.5px;
                margin-top: 10px;
            }
            QPushButton#btnLogin:hover {
                background: #b45309;
            }
            QPushButton#btnLogin:pressed {
                background: #92400e;
            }
            QLabel.footer-info {
                color: #64748b;
                font-size: 11px;
                text-align: center;
                margin-top: 15px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)

        card = QFrame()
        card.setObjectName("cardLogin")
        
        # Efecto de sombra profesional
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, 10)
        card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(10)
        card_layout.setContentsMargins(15, 10, 15, 15)

        # Barra de banderas oficiales
        flags_bar = QHBoxLayout()
        flags_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        flags_bar.setSpacing(10)
        
        flag_ve_path = os.path.join(BASE_DIR, "img", "maracaibo", "bandera_venezuela.png")
        flag_zu_path = os.path.join(BASE_DIR, "img", "maracaibo", "bandera_zulia.png")
        
        if os.path.exists(flag_ve_path):
            lbl_fve = QLabel()
            pix_ve = QPixmap(flag_ve_path).scaled(28, 18, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            lbl_fve.setPixmap(pix_ve)
            flags_bar.addWidget(lbl_fve)
            
        lbl_geo = QLabel("VENEZUELA • ZULIA • SAN FRANCISCO")
        lbl_geo.setStyleSheet("font-size: 10px; font-weight: 800; color: #f59e0b; letter-spacing: 0.5px;")
        flags_bar.addWidget(lbl_geo)
        
        if os.path.exists(flag_zu_path):
            lbl_fzu = QLabel()
            pix_zu = QPixmap(flag_zu_path).scaled(28, 18, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            lbl_fzu.setPixmap(pix_zu)
            flags_bar.addWidget(lbl_fzu)
            
        card_layout.addLayout(flags_bar)

        # Logo
        lbl_logo = QLabel()
        lbl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_path = os.path.join(BASE_DIR, "logo.jpg")
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path).scaled(86, 86, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            lbl_logo.setPixmap(pix)
        card_layout.addWidget(lbl_logo)

        # Encabezado
        lbl_title = QLabel("E.T.I. CAPITÁN ANSELMO BELLOSO")
        lbl_title.setObjectName("title")
        lbl_title.setProperty("class", "title")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(lbl_title)

        lbl_sub = QLabel("SISTEMA INSTITUCIONAL DE CONTROL DE ESTUDIO")
        lbl_sub.setProperty("class", "subtitle")
        lbl_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(lbl_sub)

        # Campos
        card_layout.addWidget(QLabel("Usuario Institucional:", objectName="field-label"))
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Ej: admin o controldeestudio")
        card_layout.addWidget(self.user_input)

        card_layout.addWidget(QLabel("Contraseña de Acceso:", objectName="field-label"))
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("••••••••••••")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.returnPressed.connect(self.verificar_login)
        card_layout.addWidget(self.pass_input)

        # Botón
        btn_login = QPushButton("INICIAR SESIÓN")
        btn_login.setObjectName("btnLogin")
        btn_login.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_login.clicked.connect(self.verificar_login)
        card_layout.addWidget(btn_login)

        # Pie
        lbl_foot = QLabel("Centro de Control de Estudio y Evaluación Académica\nAño Escolar 2026-2027 • San Francisco, Zulia")
        lbl_foot.setProperty("class", "footer-info")
        lbl_foot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_foot.setWordWrap(True)
        card_layout.addWidget(lbl_foot)

        layout.addWidget(card)

    def verificar_login(self):
        user = self.user_input.text().strip()
        pwd = self.pass_input.text().strip()

        if not user or not pwd:
            QMessageBox.warning(self, "Campos Vacíos", "Por favor ingrese su usuario y contraseña.")
            return

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, usuario, password, nombre_completo, rol, profesor_id 
            FROM usuarios 
            WHERE usuario = ? AND password = ?
        ''', (user, pwd))
        row = cursor.fetchone()

        if row:
            self.usuario_activo = {
                'id': row[0],
                'usuario': row[1],
                'nombre_completo': row[3] or row[1],
                'rol': row[4] or 'Profesor',
                'profesor_id': row[5]
            }
            conn.close()
            self.accept()
        else:
            conn.close()
            QMessageBox.warning(self, "Acceso Denegado", "Usuario o contraseña incorrectos.\nVerifique sus credenciales institucionales.")
