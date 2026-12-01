import sqlite3
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, 
                             QLineEdit, QPushButton, QLabel, QMessageBox, 
                             QInputDialog, QHeaderView, QHBoxLayout, QComboBox, QGroupBox)
from PyQt6.QtCore import Qt

class VentanaGestionUsuarios(QDialog):
    def __init__(self, db_path):
        super().__init__()
        self.db_path = db_path
        self.setWindowTitle("Gestión de Usuarios y Roles - E.T.I. Capitán Anselmo Belloso")
        self.resize(750, 520)
        
        self.setStyleSheet("""
            QDialog { background-color: #1e293b; color: #ffffff; font-family: 'Segoe UI', sans-serif; }
            QGroupBox { border: 1px solid #475569; border-radius: 8px; margin-top: 10px; font-weight: bold; color: #f59e0b; padding-top: 15px; }
            QLineEdit, QComboBox { background: #0f172a; border: 1px solid #475569; border-radius: 5px; color: #ffffff; padding: 7px; }
            QPushButton { background: #0b2545; color: #ffffff; border: 1px solid #1e40af; border-radius: 6px; padding: 8px 14px; font-weight: bold; }
            QPushButton:hover { background: #1d4ed8; }
            QPushButton#btnEliminar { background: #991b1b; border: 1px solid #b91c1c; }
            QPushButton#btnEliminar:hover { background: #dc2626; }
            QTableWidget { background: #0f172a; color: #ffffff; gridline-color: #334155; border-radius: 6px; }
            QHeaderView::section { background: #1e293b; color: #f59e0b; padding: 6px; font-weight: bold; border: 1px solid #334155; }
        """)

        layout = QVBoxLayout(self)

        # Encabezado
        h_top = QHBoxLayout()
        lbl_titulo = QLabel("<b>Directorio de Usuarios y Permisos Institucionales</b>")
        lbl_titulo.setStyleSheet("font-size: 16px; color: #f59e0b;")
        h_top.addWidget(lbl_titulo)
        
        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("🔍 Filtrar por usuario o nombre...")
        self.txt_buscar.textChanged.connect(self.filtrar_tabla)
        h_top.addWidget(self.txt_buscar)
        layout.addLayout(h_top)

        # Tabla
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Usuario", "Contraseña", "Nombre Completo", "Rol"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.itemSelectionChanged.connect(self.cargar_campos_seleccion)
        layout.addWidget(self.table)

        # Formulario de alta/modificación
        box_form = QGroupBox("Datos del Usuario")
        f_layout = QVBoxLayout(box_form)
        
        h_f1 = QHBoxLayout()
        self.in_u = QLineEdit()
        self.in_u.setPlaceholderText("Nombre de Usuario (ej: prof_garcia)")
        self.in_p = QLineEdit()
        self.in_p.setPlaceholderText("Contraseña")
        h_f1.addWidget(self.in_u)
        h_f1.addWidget(self.in_p)
        f_layout.addLayout(h_f1)

        h_f2 = QHBoxLayout()
        self.in_n = QLineEdit()
        self.in_n.setPlaceholderText("Nombre Completo (ej: Prof. Juan García)")
        self.combo_rol = QComboBox()
        self.combo_rol.addItems(["Profesor", "Control de Estudio", "Directivo", "Administrador"])
        h_f2.addWidget(self.in_n)
        h_f2.addWidget(self.combo_rol)
        f_layout.addLayout(h_f2)

        h_btns = QHBoxLayout()
        btn_save = QPushButton("💾 Guardar / Modificar Usuario")
        btn_save.clicked.connect(self.guardar_usuario)
        btn_del = QPushButton("🗑️ Eliminar Usuario")
        btn_del.setObjectName("btnEliminar")
        btn_del.clicked.connect(self.eliminar_usuario)
        h_btns.addWidget(btn_save)
        h_btns.addWidget(btn_del)
        f_layout.addLayout(h_btns)

        layout.addWidget(box_form)

        self.cargar_usuarios()

    def cargar_usuarios(self):
        conn = sqlite3.connect(self.db_path)
        data = conn.execute("SELECT usuario, password, coalesce(nombre_completo, usuario), coalesce(rol, 'Profesor') FROM usuarios ORDER BY id ASC").fetchall()
        conn.close()

        self.table.blockSignals(True)
        self.table.setRowCount(len(data))
        for i, row in enumerate(data):
            for j in range(4):
                self.table.setItem(i, j, QTableWidgetItem(str(row[j])))
        self.table.blockSignals(False)

    def filtrar_tabla(self):
        txt = self.txt_buscar.text().strip().lower()
        for i in range(self.table.rowCount()):
            u = self.table.item(i, 0).text().lower()
            nom = self.table.item(i, 2).text().lower()
            rol = self.table.item(i, 3).text().lower()
            self.table.setRowHidden(i, not (txt in u or txt in nom or txt in rol))

    def cargar_campos_seleccion(self):
        sel = self.table.selectedItems()
        if not sel:
            return
        row = sel[0].row()
        self.in_u.setText(self.table.item(row, 0).text())
        self.in_p.setText(self.table.item(row, 1).text())
        self.in_n.setText(self.table.item(row, 2).text())
        rol = self.table.item(row, 3).text()
        idx = self.combo_rol.findText(rol)
        if idx >= 0:
            self.combo_rol.setCurrentIndex(idx)

    def verificar_admin(self):
        text, ok = QInputDialog.getText(self, "Acceso Administrativo", "Clave Master de Seguridad:", QLineEdit.EchoMode.Password)
        return ok and (text == "admin" or text == "admin2026*")

    def guardar_usuario(self):
        u = self.in_u.text().strip()
        p = self.in_p.text().strip()
        n = self.in_n.text().strip()
        r = self.combo_rol.currentText()

        if not u or not p:
            QMessageBox.warning(self, "Campos Incompletos", "Usuario y Contraseña son obligatorios.")
            return

        if self.verificar_admin():
            conn = sqlite3.connect(self.db_path)
            conn.execute('''
                INSERT INTO usuarios (usuario, password, nombre_completo, rol) 
                VALUES (?, ?, ?, ?)
                ON CONFLICT(usuario) DO UPDATE SET password=excluded.password, nombre_completo=excluded.nombre_completo, rol=excluded.rol
            ''', (u, p, n or u, r))
            conn.commit()
            conn.close()
            self.cargar_usuarios()
            QMessageBox.information(self, "Éxito", f"Usuario '{u}' guardado correctamente con rol '{r}'.")
        else:
            QMessageBox.warning(self, "Denegado", "Clave Master incorrecta.")

    def eliminar_usuario(self):
        sel = self.table.currentItem()
        if not sel:
            return
        u = self.table.item(sel.row(), 0).text()
        if u == 'admin':
            QMessageBox.critical(self, "Error", "No se puede eliminar la cuenta principal de Administrador.")
            return

        if self.verificar_admin():
            conn = sqlite3.connect(self.db_path)
            conn.execute("DELETE FROM usuarios WHERE usuario=?", (u,))
            conn.commit()
            conn.close()
            self.cargar_usuarios()
            QMessageBox.information(self, "Éxito", f"Usuario '{u}' eliminado.")
        else:
            QMessageBox.warning(self, "Denegado", "Clave Master incorrecta.")
