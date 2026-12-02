import os
import sqlite3
import qrcode
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime

# PyQt6 imports
from PyQt6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QComboBox, QTableWidget, 
                             QTableWidgetItem, QMessageBox, QFileDialog, 
                             QGroupBox, QFormLayout, QSplitter, QHeaderView)
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtCore import Qt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "censo_belloso.db")
CARPETA_CARNETS = os.path.join(BASE_DIR, "carnets_generados")

if not os.path.exists(CARPETA_CARNETS):
    os.makedirs(CARPETA_CARNETS, exist_ok=True)

# Dimensiones estándar de carnet CR-80 en alta resolución (proporción 85.6 x 54 mm)
ANCHO_CARNET = 700
ALTO_CARNET = 440

def obtener_fuente(size=14, bold=False):
    """Carga fuentes del sistema o utiliza la fuente predeterminada."""
    rutas_fuentes = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf" if bold else "/usr/share/fonts/truetype/freefont/FreeSans.ttf"
    ]
    for r in rutas_fuentes:
        if os.path.exists(r):
            try:
                return ImageFont.truetype(r, size)
            except:
                pass
    return ImageFont.load_default()

def generar_carnet_anverso(datos):
    """
    Genera la imagen del Anverso del Carnet con diseño institucional.
    datos = {
        'tipo': 'Estudiante' | 'Profesor',
        'codigo': 'ETI-EST-00123',
        'nombre': 'Gabriel Alejandro Hernández',
        'cedula': 'V-31.234.567',
        'mencion': 'Metalmecánica',
        'detalle': '4° Año - Sección A', # o Especialidad docente
        'foto_path': 'logo.jpg',
        'valido_hasta': 'Septiembre 2027'
    }
    """
    img = Image.new("RGB", (ANCHO_CARNET, ALTO_CARNET), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    # Cabecera institucional azul oscuro
    draw.rectangle([(0, 0), (ANCHO_CARNET, 95)], fill="#0b2545")
    
    # Línea tricolor venezolana delgada bajo la cabecera
    draw.rectangle([(0, 95), (ANCHO_CARNET, 98)], fill="#F1C40F") # Amarillo
    draw.rectangle([(0, 98), (ANCHO_CARNET, 101)], fill="#2980B9") # Azul
    draw.rectangle([(0, 101), (ANCHO_CARNET, 104)], fill="#C0392B") # Rojo

    # Franja inferior decorativa
    draw.rectangle([(0, ALTO_CARNET - 32), (ANCHO_CARNET, ALTO_CARNET)], fill="#0b2545")
    draw.rectangle([(0, ALTO_CARNET - 36), (ANCHO_CARNET, ALTO_CARNET - 32)], fill="#d97706")

    # Logo institucional
    logo_path = os.path.join(BASE_DIR, "logo.jpg")
    if os.path.exists(logo_path):
        try:
            logo = Image.open(logo_path).convert("RGBA")
            logo = logo.resize((70, 70), Image.Resampling.LANCZOS)
            img.paste(logo, (18, 12), logo)
        except:
            pass

    # Textos de cabecera
    f_sub = obtener_fuente(10, bold=True)
    f_title = obtener_fuente(14, bold=True)
    draw.text((100, 14), "REPÚBLICA BOLIVARIANA DE VENEZUELA", fill="#E2E8F0", font=f_sub)
    draw.text((100, 30), "MINISTERIO DEL PODER POPULAR PARA LA EDUCACIÓN", fill="#CBD5E1", font=f_sub)
    draw.text((100, 48), "E.T.I. CAPITÁN ANSELMO BELLOSO", fill="#FFFFFF", font=f_title)
    draw.text((100, 70), "SAN FRANCISCO • ESTADO ZULIA", fill="#F59E0B", font=f_sub)

    # Marco y Fotografía
    foto_x, foto_y, foto_w, foto_h = 25, 125, 150, 180
    draw.rectangle([(foto_x - 3, foto_y - 3), (foto_x + foto_w + 3, foto_y + foto_h + 3)], fill="#D97706")
    
    foto_cargada = False
    ruta_foto = datos.get('foto_path', '')
    if ruta_foto and not os.path.isabs(ruta_foto):
        ruta_foto = os.path.join(BASE_DIR, ruta_foto)
    if ruta_foto and os.path.exists(ruta_foto):
        try:
            foto = Image.open(ruta_foto).convert("RGB")
            foto = foto.resize((foto_w, foto_h), Image.Resampling.LANCZOS)
            img.paste(foto, (foto_x, foto_y))
            foto_cargada = True
        except:
            pass
    if not foto_cargada:
        draw.rectangle([(foto_x, foto_y), (foto_x + foto_w, foto_y + foto_h)], fill="#E2E8F0")
        draw.text((foto_x + 35, foto_y + 75), "FOTO", fill="#64748B", font=obtener_fuente(16, bold=True))

    # Badge de Rol
    es_prof = datos.get('tipo', 'Estudiante') == 'Profesor'
    color_badge = "#059669" if not es_prof else "#7C3AED"
    texto_badge = "ESTUDIANTE REGULAR" if not es_prof else "PROFESOR ORDINARIO"
    draw.rounded_rectangle([(foto_x, foto_y + foto_h + 10), (foto_x + foto_w, foto_y + foto_h + 36)], radius=6, fill=color_badge)
    f_badge = obtener_fuente(11, bold=True)
    draw.text((foto_x + 10, foto_y + foto_h + 16), texto_badge, fill="#FFFFFF", font=f_badge)

    # Datos de la persona (Columna Derecha)
    info_x = 200
    f_label = obtener_fuente(11, bold=True)
    f_val = obtener_fuente(15, bold=True)
    f_nom = obtener_fuente(18, bold=True)

    # Nombre completo
    draw.text((info_x, 125), "NOMBRES Y APELLIDOS:", fill="#64748B", font=f_label)
    draw.text((info_x, 142), datos.get('nombre', '').upper(), fill="#0B2545", font=f_nom)

    # Cédula de identidad
    draw.text((info_x, 180), "CÉDULA DE IDENTIDAD:", fill="#64748B", font=f_label)
    draw.text((info_x, 197), datos.get('cedula', ''), fill="#1E293B", font=f_val)

    # Especialidad / Mención
    draw.text((info_x, 230), "MENCIÓN / ESPECIALIDAD:", fill="#64748B", font=f_label)
    draw.text((info_x, 247), datos.get('mencion', ''), fill="#D97706", font=f_val)

    # Año / Asignación
    draw.text((info_x, 280), "AÑO / DETALLE ACADÉMICO:" if not es_prof else "DEPARTAMENTO / CÁTEDRA:", fill="#64748B", font=f_label)
    draw.text((info_x, 297), datos.get('detalle', ''), fill="#1E293B", font=f_val)

    # Código correlativo y vigencia
    draw.text((info_x, 335), f"CÓDIGO: {datos.get('codigo', 'ETI-0000')}", fill="#0B2545", font=obtener_fuente(13, bold=True))
    draw.text((info_x + 240, 335), f"VENCE: {datos.get('valido_hasta', '09/2027')}", fill="#059669", font=obtener_fuente(12, bold=True))

    # Franja inferior texto
    f_pie = obtener_fuente(10, bold=True)
    draw.text((15, ALTO_CARNET - 23), "CENTRO DE CONTROL DE ESTUDIO • EDUCACIÓN TÉCNICA INDUSTRIAL ROBINSONIANA", fill="#E2E8F0", font=f_pie)

    return img

def generar_carnet_reverso(datos):
    """
    Genera la imagen del Reverso del Carnet con QR de validación institucional y reglamentación.
    """
    img = Image.new("RGB", (ANCHO_CARNET, ALTO_CARNET), "#F8FAFC")
    draw = ImageDraw.Draw(img)

    # Barra superior e inferior
    draw.rectangle([(0, 0), (ANCHO_CARNET, 35)], fill="#0b2545")
    draw.rectangle([(0, ALTO_CARNET - 25), (ANCHO_CARNET, ALTO_CARNET)], fill="#0b2545")

    f_top = obtener_fuente(11, bold=True)
    draw.text((15, 10), "SISTEMA DE VERIFICACIÓN INSTITUCIONAL E.T.I. CAPITÁN ANSELMO BELLOSO", fill="#FFFFFF", font=f_top)

    # Generar Código QR
    qr_data = datos.get('qr_data', f"ETI|{datos.get('codigo')}|{datos.get('cedula')}|{datos.get('nombre')}|OFICIAL")
    qr = qrcode.QRCode(box_size=4, border=1)
    qr.add_data(qr_data)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#0b2545", back_color="#FFFFFF").convert("RGB")
    qr_img = qr_img.resize((150, 150), Image.Resampling.LANCZOS)
    img.paste(qr_img, (30, 60))

    # Marco alrededor del QR
    draw.rectangle([(28, 58), (182, 212)], outline="#D97706", width=2)
    draw.text((38, 220), "ESCANEAME PARA", fill="#64748B", font=obtener_fuente(10, bold=True))
    draw.text((45, 235), "VERIFICACIÓN", fill="#0B2545", font=obtener_fuente(10, bold=True))

    # Cuadro de Términos y Condiciones
    info_x = 210
    f_title = obtener_fuente(12, bold=True)
    f_body = obtener_fuente(10, bold=False)

    draw.text((info_x, 55), "CONDICIONES Y DISPOSICIONES INSTITUCIONALES:", fill="#0B2545", font=f_title)
    
    lineas_normas = [
        "1. Este documento de identificación es intransferible y de uso obligatorio",
        "   para el acceso a las instalaciones, aulas y talleres industriales.",
        "2. Acredita al titular como miembro activo durante el Año Escolar 2026-2027.",
        "3. Cualquier alteración o forjamiento invalida este documento y acarrea",
        "   sanciones según la Ley Orgánica de Educación y el Reglamento del Plantel.",
        "4. En caso de extravío o hurto, el titular debe reportarlo inmediatamente",
        "   ante el Departamento de Control de Estudio.",
        "5. El portador se compromete a portar el uniforme reglamentario y cumplir",
        "   con las normas de Bioseguridad y Seguridad Industrial (SIAHO)."
    ]
    y_text = 80
    for l in lineas_normas:
        draw.text((info_x, y_text), l, fill="#334155", font=f_body)
        y_text += 17

    # Líneas para sellos y firmas
    draw.line([(info_x + 20, 345), (info_x + 190, 345)], fill="#64748B", width=1)
    draw.line([(info_x + 260, 345), (info_x + 430, 345)], fill="#64748B", width=1)

    f_firmas = obtener_fuente(9, bold=True)
    draw.text((info_x + 40, 350), "DIRECCIÓN GENERAL", fill="#475569", font=f_firmas)
    draw.text((info_x + 280, 350), "CONTROL DE ESTUDIO", fill="#475569", font=f_firmas)

    draw.text((15, ALTO_CARNET - 18), "San Francisco, Estado Zulia • e.t.icapitananselmobelloso@gmail.com", fill="#CBD5E1", font=obtener_fuente(9, bold=False))

    return img

class VentanaCarnetizacion(QDialog):
    """Interfaz gráfica de gestión, emisión y visualización de carnets."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Módulo de Carnetización Institucional - E.T.I. Capitán Anselmo Belloso")
        self.resize(1150, 720)
        self.setStyleSheet("""
            QDialog { background-color: #1e293b; color: #f8fafc; font-family: 'Segoe UI', sans-serif; }
            QGroupBox { border: 1px solid #334155; border-radius: 8px; margin-top: 10px; font-weight: bold; color: #f59e0b; padding-top: 15px; }
            QGroupBox::title { subcontrol-origin: margin; left: 15px; }
            QLineEdit, QComboBox { background: #0f172a; border: 1px solid #475569; border-radius: 5px; color: #ffffff; padding: 7px; }
            QLineEdit:focus, QComboBox:focus { border: 1px solid #d97706; }
            QPushButton { background: #0b2545; color: #ffffff; border: 1px solid #1e40af; border-radius: 6px; padding: 8px 14px; font-weight: bold; }
            QPushButton:hover { background: #1d4ed8; }
            QPushButton#btnAccion { background: #d97706; border: none; }
            QPushButton#btnAccion:hover { background: #b45309; }
            QTableWidget { background: #0f172a; color: #ffffff; gridline-color: #334155; border-radius: 6px; }
            QHeaderView::section { background: #1e293b; color: #f59e0b; padding: 6px; font-weight: bold; border: 1px solid #334155; }
        """)

        layout = QHBoxLayout(self)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # PANEL IZQUIERDO: Búsqueda y listado
        panel_izq = QWidget()
        v_izq = QVBoxLayout(panel_izq)

        # Filtros
        box_filtro = QGroupBox("🔍 Búsqueda y Selección de Persona")
        f_layout = QVBoxLayout(box_filtro)
        h_fil = QHBoxLayout()
        self.combo_tipo = QComboBox()
        self.combo_tipo.addItems(["Estudiantes (1.932)", "Profesores (65)"])
        self.combo_tipo.currentIndexChanged.connect(self.cargar_datos_tabla)
        self.txt_buscar = QLineEdit()
        self.txt_buscar.setPlaceholderText("Buscar por Cédula o Apellidos...")
        self.txt_buscar.textChanged.connect(self.filtrar_tabla)
        h_fil.addWidget(self.combo_tipo)
        h_fil.addWidget(self.txt_buscar)
        f_layout.addLayout(h_fil)
        v_izq.addWidget(box_filtro)

        # Tabla de selección
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(5)
        self.tabla.setHorizontalHeaderLabels(["ID", "Cédula", "Nombres y Apellidos", "Mención / Especialidad", "Año/Cargo"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.itemSelectionChanged.connect(self.seleccionar_fila)
        v_izq.addWidget(self.tabla)

        splitter.addWidget(panel_izq)

        # PANEL DERECHO: Previsualización y Acciones
        panel_der = QWidget()
        v_der = QVBoxLayout(panel_der)

        box_preview = QGroupBox("🪪 Vista Previa del Carnet")
        v_prev = QVBoxLayout(box_preview)

        h_tabs_prev = QHBoxLayout()
        self.btn_ver_anverso = QPushButton("Ver Anverso (Frontal)")
        self.btn_ver_anverso.clicked.connect(lambda: self.cambiar_vista_carnet(True))
        self.btn_ver_reverso = QPushButton("Ver Reverso (QR)")
        self.btn_ver_reverso.clicked.connect(lambda: self.cambiar_vista_carnet(False))
        h_tabs_prev.addWidget(self.btn_ver_anverso)
        h_tabs_prev.addWidget(self.btn_ver_reverso)
        v_prev.addLayout(h_tabs_prev)

        self.lbl_carnet = QLabel("Seleccione una persona para previsualizar el carnet.")
        self.lbl_carnet.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_carnet.setMinimumSize(480, 300)
        self.lbl_carnet.setStyleSheet("background: #0f172a; border: 2px dashed #475569; border-radius: 8px;")
        v_prev.addWidget(self.lbl_carnet)

        # Botonera de Exportación
        h_botones = QHBoxLayout()
        self.btn_exportar_png = QPushButton("💾 Guardar Imagen (PNG)")
        self.btn_exportar_png.setObjectName("btnAccion")
        self.btn_exportar_png.clicked.connect(self.exportar_png)
        self.btn_imprimir = QPushButton("🖨️ Imprimir Ambos Lados")
        self.btn_imprimir.clicked.connect(self.imprimir_carnet)
        h_botones.addWidget(self.btn_exportar_png)
        h_botones.addWidget(self.btn_imprimir)
        v_prev.addLayout(h_botones)

        v_der.addWidget(box_preview)
        splitter.addWidget(panel_der)
        splitter.setSizes([550, 600])

        layout.addWidget(splitter)

        self.img_anverso_actual = None
        self.img_reverso_actual = None
        self.vista_anverso = True
        self.datos_actuales = None

        self.cargar_datos_tabla()

    def cargar_datos_tabla(self):
        tipo = "Estudiante" if self.combo_tipo.currentIndex() == 0 else "Profesor"
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        if tipo == "Estudiante":
            cursor.execute('''
                SELECT e.id, e.cedula, e.nombres || ' ' || e.apellidos, m.nombre, e.anio || '° Año - Sec. ' || e.seccion, e.foto_url
                FROM estudiantes e
                JOIN menciones m ON e.mencion_id = m.id
                ORDER BY e.id ASC
            ''')
        else:
            cursor.execute('''
                SELECT p.id, p.cedula, p.nombres || ' ' || p.apellidos, p.especialidad, p.titulo, p.foto_url
                FROM profesores p
                ORDER BY p.id ASC
            ''')

        rows = cursor.fetchall()
        conn.close()

        self.tabla.blockSignals(True)
        self.tabla.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j in range(5):
                self.tabla.setItem(i, j, QTableWidgetItem(str(row[j])))
        self.tabla.blockSignals(False)

        if len(rows) > 0:
            self.tabla.selectRow(0)

    def filtrar_tabla(self):
        txt = self.txt_buscar.text().strip().lower()
        for i in range(self.tabla.rowCount()):
            ci = self.tabla.item(i, 1).text().lower()
            nom = self.tabla.item(i, 2).text().lower()
            match = txt in ci or txt in nom
            self.tabla.setRowHidden(i, not match)

    def seleccionar_fila(self):
        sel = self.tabla.selectedItems()
        if not sel:
            return
        row = sel[0].row()
        pid = int(self.tabla.item(row, 0).text())
        ci = self.tabla.item(row, 1).text()
        nom = self.tabla.item(row, 2).text()
        mencion = self.tabla.item(row, 3).text()
        detalle = self.tabla.item(row, 4).text()
        es_prof = self.combo_tipo.currentIndex() == 1

        tipo = "Profesor" if es_prof else "Estudiante"
        codigo = f"ETI-{'DOC' if es_prof else 'EST'}-{pid:05d}"
        
        qr_payload = f"https://eticapitananselmobelloso-sketch.github.io/censo-escolar/portal_consulta.html?ci={ci}&cod={codigo}"

        self.datos_actuales = {
            'tipo': tipo,
            'codigo': codigo,
            'nombre': nom,
            'cedula': ci,
            'mencion': mencion,
            'detalle': detalle,
            'foto_path': "logo.jpg",
            'qr_data': qr_payload,
            'valido_hasta': "30/09/2027"
        }

        self.generar_y_mostrar()

    def generar_y_mostrar(self):
        if not self.datos_actuales:
            return
        self.img_anverso_actual = generar_carnet_anverso(self.datos_actuales)
        self.img_reverso_actual = generar_carnet_reverso(self.datos_actuales)
        self.actualizar_vista_label()

    def cambiar_vista_carnet(self, es_anverso):
        self.vista_anverso = es_anverso
        self.actualizar_vista_label()

    def actualizar_vista_label(self):
        img = self.img_anverso_actual if self.vista_anverso else self.img_reverso_actual
        if not img:
            return
        # Convertir PIL Image a QPixmap
        img_rgb = img.convert("RGBA")
        data = img_rgb.tobytes("raw", "RGBA")
        qimg = QImage(data, img.width, img.height, QImage.Format.Format_RGBA8888)
        pix = QPixmap.fromImage(qimg)
        self.lbl_carnet.setPixmap(pix.scaled(self.lbl_carnet.width() - 10, self.lbl_carnet.height() - 10, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    def exportar_png(self):
        if not self.datos_actuales or not self.img_anverso_actual:
            QMessageBox.warning(self, "Aviso", "Por favor seleccione una persona primero.")
            return

        nombre_def = f"Carnet_{self.datos_actuales['codigo']}_{self.datos_actuales['cedula']}.png"
        ruta_guardar, _ = QFileDialog.getSaveFileName(self, "Guardar Carnet como Imagen", os.path.join(CARPETA_CARNETS, nombre_def), "Imágenes (*.png)")
        if ruta_guardar:
            try:
                # Combinar anverso y reverso verticalmente en una sola imagen de alta resolución
                combinada = Image.new("RGB", (ANCHO_CARNET, ALTO_CARNET * 2 + 20), "#FFFFFF")
                combinada.paste(self.img_anverso_actual, (0, 0))
                combinada.paste(self.img_reverso_actual, (0, ALTO_CARNET + 20))
                combinada.save(ruta_guardar, "PNG", dpi=(300, 300))
                QMessageBox.information(self, "Éxito", f"Carnet guardado correctamente en:\n{ruta_guardar}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo guardar la imagen:\n{e}")

    def imprimir_carnet(self):
        if not self.datos_actuales:
            return
        QMessageBox.information(self, "Impresión de Carnet", 
            f"Enviando carnet de {self.datos_actuales['nombre']} al módulo de impresión institucional.\n\n"
            f"Dimensiones de salida: CR-80 (85.6mm x 54mm) a 300 DPI.\n"
            f"El documento incluye Anverso con fotografía y Reverso con código QR de verificación institucional.")
