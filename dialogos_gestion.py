import sqlite3
import os
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QComboBox, QMessageBox, 
                             QFormLayout, QGroupBox, QDateEdit, QSpinBox)
from PyQt6.QtCore import Qt, QDate

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "censo_belloso.db")

ESTILO_DIALOGO = """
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
    QLabel { color: #cbd5e1; font-weight: 600; font-size: 13px; }
    QLineEdit, QComboBox, QDateEdit, QSpinBox {
        background-color: #152238;
        color: #ffffff;
        border: 1.5px solid #283e60;
        border-radius: 6px;
        padding: 8px 10px;
        font-size: 13px;
    }
    QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QSpinBox:focus {
        border: 1.5px solid #f59e0b;
        background-color: #1a2a47;
    }
    QPushButton#btnGuardar {
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #059669, stop:1 #10b981);
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 10px 18px;
        font-weight: bold;
    }
    QPushButton#btnGuardar:hover { background: #047857; }
    QPushButton#btnCancelar {
        background: #334155;
        color: #e2e8f0;
        border: none;
        border-radius: 6px;
        padding: 10px 18px;
        font-weight: bold;
    }
    QPushButton#btnCancelar:hover { background: #475569; }
"""

# =============================================================================
# DIÁLOGO DE ESTUDIANTE (REGISTRO Y MODIFICACIÓN)
# =============================================================================
class DialogoEstudiante(QDialog):
    def __init__(self, parent=None, estudiante_id=None):
        super().__init__(parent)
        self.estudiante_id = estudiante_id
        modo = "Modificar" if estudiante_id else "Registrar Nuevo"
        self.setWindowTitle(f"{modo} Estudiante • E.T.I. Capitán Anselmo Belloso")
        self.setFixedSize(650, 680)
        self.setStyleSheet(ESTILO_DIALOGO)

        layout = QVBoxLayout(self)

        # 1. Datos del Alumno
        box_al = QGroupBox("Datos Personales del Estudiante")
        form_al = QFormLayout(box_al)

        self.txt_cedula = QLineEdit()
        self.txt_cedula.setPlaceholderText("Ej: V-31456789")
        form_al.addRow("Cédula de Identidad:", self.txt_cedula)

        self.txt_nombres = QLineEdit()
        self.txt_nombres.setPlaceholderText("Ej: Gabriel Alejandro")
        form_al.addRow("Nombres:", self.txt_nombres)

        self.txt_apellidos = QLineEdit()
        self.txt_apellidos.setPlaceholderText("Ej: Hernández Mendoza")
        form_al.addRow("Apellidos:", self.txt_apellidos)

        h_gen_edad = QHBoxLayout()
        self.date_nac = QDateEdit()
        self.date_nac.setCalendarPopup(True)
        self.date_nac.setDate(QDate(2010, 1, 15))
        self.combo_genero = QComboBox()
        self.combo_genero.addItems(["Masculino", "Femenino"])
        self.spin_edad = QSpinBox()
        self.spin_edad.setRange(10, 25)
        self.spin_edad.setValue(14)
        h_gen_edad.addWidget(QLabel("Nacimiento:"))
        h_gen_edad.addWidget(self.date_nac)
        h_gen_edad.addWidget(QLabel("Género:"))
        h_gen_edad.addWidget(self.combo_genero)
        h_gen_edad.addWidget(QLabel("Edad:"))
        h_gen_edad.addWidget(self.spin_edad)
        form_al.addRow("Datos Demográficos:", h_gen_edad)

        self.txt_email = QLineEdit()
        self.txt_email.setPlaceholderText("alumno@etibelloso.edu.ve")
        form_al.addRow("Correo Electrónico:", self.txt_email)

        self.txt_telefono = QLineEdit()
        self.txt_telefono.setPlaceholderText("0414-1234567")
        form_al.addRow("Teléfono de Contacto:", self.txt_telefono)

        self.txt_direccion = QLineEdit()
        self.txt_direccion.setPlaceholderText("Sector, calle o parroquia")
        form_al.addRow("Dirección de Habitación:", self.txt_direccion)

        layout.addWidget(box_al)

        # 2. Datos Académicos
        box_ac = QGroupBox("Asignación Académica y Mención Técnica")
        form_ac = QFormLayout(box_ac)

        self.combo_mencion = QComboBox()
        self.combo_anio = QComboBox()
        for a in range(1, 7): self.combo_anio.addItem(f"{a}° Año", a)
        self.combo_seccion = QComboBox()
        self.combo_seccion.addItems(["A", "B", "C", "D"])

        h_acad = QHBoxLayout()
        h_acad.addWidget(self.combo_anio)
        h_acad.addWidget(QLabel("Sección:"))
        h_acad.addWidget(self.combo_seccion)

        form_ac.addRow("Mención / Especialidad:", self.combo_mencion)
        form_ac.addRow("Año y Sección:", h_acad)

        self.combo_estado = QComboBox()
        self.combo_estado.addItems(["Activo", "Inactivo", "Graduado", "Retirado"])
        form_ac.addRow("Estatus del Alumno:", self.combo_estado)

        layout.addWidget(box_ac)

        # 3. Datos del Representante Legal
        box_rep = QGroupBox("Datos del Representante Legal")
        form_rep = QFormLayout(box_rep)

        self.txt_rep_nombre = QLineEdit()
        self.txt_rep_nombre.setPlaceholderText("Nombre y apellido del representante")
        form_rep.addRow("Nombre Completo:", self.txt_rep_nombre)

        self.txt_rep_cedula = QLineEdit()
        self.txt_rep_cedula.setPlaceholderText("V-15000000")
        form_rep.addRow("Cédula de Identidad:", self.txt_rep_cedula)

        self.txt_rep_tel = QLineEdit()
        self.txt_rep_tel.setPlaceholderText("0414-0000000")
        form_rep.addRow("Teléfono Móvil:", self.txt_rep_tel)

        self.txt_rep_email = QLineEdit()
        self.txt_rep_email.setPlaceholderText("representante@gmail.com")
        form_rep.addRow("Correo Electrónico:", self.txt_rep_email)

        layout.addWidget(box_rep)

        # Botones de Acción
        h_btns = QHBoxLayout()
        h_btns.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.setObjectName("btnCancelar")
        btn_cancel.clicked.connect(self.reject)

        btn_save = QPushButton("💾 Guardar Estudiante")
        btn_save.setObjectName("btnGuardar")
        btn_save.clicked.connect(self.guardar_datos)

        h_btns.addWidget(btn_cancel)
        h_btns.addWidget(btn_save)
        layout.addLayout(h_btns)

        self.cargar_menciones()
        if self.estudiante_id:
            self.cargar_datos_existentes()

    def cargar_menciones(self):
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            for row in cursor.execute("SELECT id, nombre FROM menciones ORDER BY id"):
                self.combo_mencion.addItem(row[1], row[0])

    def cargar_datos_existentes(self):
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT cedula, nombres, apellidos, fecha_nacimiento, edad, genero, email, telefono, direccion,
                       mencion_id, anio, seccion, nombre_representante, cedula_representante, telefono_representante, email_representante, estado
                FROM estudiantes WHERE id = ?
            ''', (self.estudiante_id,))
            row = cursor.fetchone()
            if row:
                self.txt_cedula.setText(row[0] or "")
                self.txt_nombres.setText(row[1] or "")
                self.txt_apellidos.setText(row[2] or "")
                if row[3]: self.date_nac.setDate(QDate.fromString(row[3], "yyyy-MM-dd"))
                self.spin_edad.setValue(row[4] or 14)
                idx_g = self.combo_genero.findText(row[5] or "Masculino")
                if idx_g >= 0: self.combo_genero.setCurrentIndex(idx_g)
                self.txt_email.setText(row[6] or "")
                self.txt_telefono.setText(row[7] or "")
                self.txt_direccion.setText(row[8] or "")
                
                idx_m = self.combo_mencion.findData(row[9])
                if idx_m >= 0: self.combo_mencion.setCurrentIndex(idx_m)
                idx_a = self.combo_anio.findData(row[10])
                if idx_a >= 0: self.combo_anio.setCurrentIndex(idx_a)
                idx_s = self.combo_seccion.findText(row[11] or "A")
                if idx_s >= 0: self.combo_seccion.setCurrentIndex(idx_s)

                self.txt_rep_nombre.setText(row[12] or "")
                self.txt_rep_cedula.setText(row[13] or "")
                self.txt_rep_tel.setText(row[14] or "")
                self.txt_rep_email.setText(row[15] or "")
                idx_est = self.combo_estado.findText(row[16] or "Activo")
                if idx_est >= 0: self.combo_estado.setCurrentIndex(idx_est)

    def guardar_datos(self):
        ci = self.txt_cedula.text().strip()
        nom = self.txt_nombres.text().strip()
        ape = self.txt_apellidos.text().strip()
        mid = self.combo_mencion.currentData()
        anio = self.combo_anio.currentData()
        sec = self.combo_seccion.currentText()

        if not ci or not nom or not ape:
            QMessageBox.warning(self, "Campos Requeridos", "Cédula, Nombres y Apellidos son obligatorios.")
            return

        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            if self.estudiante_id:
                cursor.execute('''
                    UPDATE estudiantes SET
                        cedula=?, nombres=?, apellidos=?, fecha_nacimiento=?, edad=?, genero=?, email=?, telefono=?, direccion=?,
                        mencion_id=?, anio=?, seccion=?, nombre_representante=?, cedula_representante=?, telefono_representante=?, email_representante=?, estado=?
                    WHERE id=?
                ''', (
                    ci, nom, ape, self.date_nac.date().toString("yyyy-MM-dd"), self.spin_edad.value(),
                    self.combo_genero.currentText(), self.txt_email.text().strip(), self.txt_telefono.text().strip(),
                    self.txt_direccion.text().strip(), mid, anio, sec, self.txt_rep_nombre.text().strip(),
                    self.txt_rep_cedula.text().strip(), self.txt_rep_tel.text().strip(), self.txt_rep_email.text().strip(),
                    self.combo_estado.currentText(), self.estudiante_id
                ))
            else:
                # Comprobar cédula única
                cursor.execute("SELECT id FROM estudiantes WHERE cedula = ?", (ci,))
                if cursor.fetchone():
                    QMessageBox.warning(self, "Cédula Duplicada", f"Ya existe un estudiante registrado con la cédula {ci}.")
                    return
                cursor.execute('''
                    INSERT INTO estudiantes (
                        cedula, nombres, apellidos, fecha_nacimiento, edad, genero, email, telefono, direccion,
                        mencion_id, anio, seccion, nombre_representante, cedula_representante, telefono_representante, email_representante, estado, foto_url
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'logo.jpg')
                ''', (
                    ci, nom, ape, self.date_nac.date().toString("yyyy-MM-dd"), self.spin_edad.value(),
                    self.combo_genero.currentText(), self.txt_email.text().strip(), self.txt_telefono.text().strip(),
                    self.txt_direccion.text().strip(), mid, anio, sec, self.txt_rep_nombre.text().strip(),
                    self.txt_rep_cedula.text().strip(), self.txt_rep_tel.text().strip(), self.txt_rep_email.text().strip(),
                    self.combo_estado.currentText()
                ))
            conn.commit()

        QMessageBox.information(self, "Operación Exitosa", f"Estudiante {nom} {ape} guardado correctamente.")
        self.accept()


# =============================================================================
# DIÁLOGO DE PROFESOR (REGISTRO Y MODIFICACIÓN)
# =============================================================================
class DialogoProfesor(QDialog):
    def __init__(self, parent=None, profesor_id=None):
        super().__init__(parent)
        self.profesor_id = profesor_id
        modo = "Modificar" if profesor_id else "Registrar Nuevo"
        self.setWindowTitle(f"{modo} Profesor • E.T.I. Capitán Anselmo Belloso")
        self.setFixedSize(560, 520)
        self.setStyleSheet(ESTILO_DIALOGO)

        layout = QVBoxLayout(self)

        box_prof = QGroupBox("Datos del Docente")
        form = QFormLayout(box_prof)

        self.txt_cedula = QLineEdit()
        self.txt_cedula.setPlaceholderText("Ej: V-12345678")
        form.addRow("Cédula de Identidad:", self.txt_cedula)

        self.txt_nombres = QLineEdit()
        self.txt_nombres.setPlaceholderText("Ej: José Gregorio")
        form.addRow("Nombres:", self.txt_nombres)

        self.txt_apellidos = QLineEdit()
        self.txt_apellidos.setPlaceholderText("Ej: Villalobos Finol")
        form.addRow("Apellidos:", self.txt_apellidos)

        self.txt_email = QLineEdit()
        self.txt_email.setPlaceholderText("profesor@etibelloso.edu.ve")
        form.addRow("Correo Electrónico:", self.txt_email)

        self.txt_telefono = QLineEdit()
        self.txt_telefono.setPlaceholderText("0414-0000000")
        form.addRow("Teléfono de Contacto:", self.txt_telefono)

        self.combo_titulo = QComboBox()
        self.combo_titulo.addItems([
            "Ingeniero Mecánico", "Ingeniero Industrial", "Ingeniero Químico", 
            "Ingeniero Electrónico", "Ingeniero de Petróleo", "Licenciado en Educación Técnica",
            "Técnico Superior Universitario", "Magíster en Educación"
        ])
        form.addRow("Título Profesional:", self.combo_titulo)

        self.txt_especialidad = QLineEdit()
        self.txt_especialidad.setPlaceholderText("Ej: Máquinas y Herramientas, Térmica, PLC...")
        form.addRow("Especialidad Técnica:", self.txt_especialidad)

        self.combo_mencion = QComboBox()
        form.addRow("Mención Adscrita:", self.combo_mencion)

        self.combo_estado = QComboBox()
        self.combo_estado.addItems(["Activo", "Permiso", "Reposo", "Inactivo"])
        form.addRow("Estatus Docente:", self.combo_estado)

        layout.addWidget(box_prof)

        # Botones
        h_btns = QHBoxLayout()
        h_btns.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.setObjectName("btnCancelar")
        btn_cancel.clicked.connect(self.reject)

        btn_save = QPushButton("💾 Guardar Docente")
        btn_save.setObjectName("btnGuardar")
        btn_save.clicked.connect(self.guardar_datos)

        h_btns.addWidget(btn_cancel)
        h_btns.addWidget(btn_save)
        layout.addLayout(h_btns)

        self.cargar_menciones()
        if self.profesor_id:
            self.cargar_datos_existentes()

    def cargar_menciones(self):
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            self.combo_mencion.addItem("Cátedras Comunes / Talleres Básicos", None)
            for row in cursor.execute("SELECT id, nombre FROM menciones ORDER BY id"):
                self.combo_mencion.addItem(row[1], row[0])

    def cargar_datos_existentes(self):
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT cedula, nombres, apellidos, email, telefono, titulo, especialidad, mencion_id, estado
                FROM profesores WHERE id = ?
            ''', (self.profesor_id,))
            row = cursor.fetchone()
            if row:
                self.txt_cedula.setText(row[0] or "")
                self.txt_nombres.setText(row[1] or "")
                self.txt_apellidos.setText(row[2] or "")
                self.txt_email.setText(row[3] or "")
                self.txt_telefono.setText(row[4] or "")
                idx_t = self.combo_titulo.findText(row[5] or "")
                if idx_t >= 0: self.combo_titulo.setCurrentIndex(idx_t)
                self.txt_especialidad.setText(row[6] or "")
                idx_m = self.combo_mencion.findData(row[7])
                if idx_m >= 0: self.combo_mencion.setCurrentIndex(idx_m)
                idx_e = self.combo_estado.findText(row[8] or "Activo")
                if idx_e >= 0: self.combo_estado.setCurrentIndex(idx_e)

    def guardar_datos(self):
        ci = self.txt_cedula.text().strip()
        nom = self.txt_nombres.text().strip()
        ape = self.txt_apellidos.text().strip()
        email = self.txt_email.text().strip()

        if not ci or not nom or not ape:
            QMessageBox.warning(self, "Campos Requeridos", "Cédula, Nombres y Apellidos son obligatorios.")
            return

        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            if self.profesor_id:
                cursor.execute('''
                    UPDATE profesores SET
                        cedula=?, nombres=?, apellidos=?, email=?, telefono=?, titulo=?, especialidad=?, mencion_id=?, estado=?
                    WHERE id=?
                ''', (
                    ci, nom, ape, email, self.txt_telefono.text().strip(), self.combo_titulo.currentText(),
                    self.txt_especialidad.text().strip(), self.combo_mencion.currentData(), self.combo_estado.currentText(),
                    self.profesor_id
                ))
            else:
                cursor.execute("SELECT id FROM profesores WHERE cedula = ?", (ci,))
                if cursor.fetchone():
                    QMessageBox.warning(self, "Cédula Duplicada", f"Ya existe un profesor registrado con la cédula {ci}.")
                    return
                cursor.execute('''
                    INSERT INTO profesores (
                        cedula, nombres, apellidos, email, telefono, titulo, especialidad, mencion_id, estado, foto_url
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'logo.jpg')
                ''', (
                    ci, nom, ape, email, self.txt_telefono.text().strip(), self.combo_titulo.currentText(),
                    self.txt_especialidad.text().strip(), self.combo_mencion.currentData(), self.combo_estado.currentText()
                ))
                new_pid = cursor.lastrowid

                # Crear usuario de acceso para el profesor
                user_code = f"prof_{nom.lower()[:3]}{ape.lower()[:4]}{new_pid}"
                pass_code = f"EtiProf{new_pid}*"
                cursor.execute('''
                    INSERT OR IGNORE INTO usuarios (usuario, password, nombre_completo, rol, profesor_id)
                    VALUES (?, ?, ?, 'Profesor', ?)
                ''', (user_code, pass_code, f"Prof. {nom} {ape}", new_pid))

            conn.commit()

        QMessageBox.information(self, "Docente Registrado", f"Profesor(a) {nom} {ape} guardado con éxito.")
        self.accept()
