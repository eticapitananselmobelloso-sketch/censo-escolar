# Sistema Institucional y Portal Web Oficial
## Escuela Técnica Industrial Robinsoniana "Capitán Anselmo Belloso"
### San Francisco - Estado Zulia, Venezuela

Este repositorio contiene la solución tecnológica integral para la **E.T.I. Capitán Anselmo Belloso**, articulando en un mismo entorno el **Portal Web Institucional y Formulario de Censo** (desplegado en GitHub Pages) con el **Sistema de Gestión de Escritorio y Carnetización** (desarrollado en Python con PyQt6 y SQLite).

---

## 🏛️ Contexto Institucional
- **Capacidad Estudiantil:** 1.932 estudiantes matriculados en 6 años de formación técnica.
- **Claustro Docente:** 65 profesores especialistas en áreas científicas, técnicas y de taller.
- **Oferta Académica:** 9 Menciones Técnicas Industriales:
  1. *Especialidad Transporte - Multimodal*
  2. *Especialidad Transporte - Terrestre*
  3. *Especialidad Industrial - Mención Metalmecánica*
  4. *Especialidad Industrial - Mención Electrónica*
  5. *Especialidad Industrial - Mención Mecánica Térmica*
  6. *Especialidad Industrial - Mención Química Industrial*
  7. *Especialidad Hidrocarburos - Mención Refinación y Petroquímica*
  8. *Especialidad Hidrocarburos - Mención Petróleo y Gas*
  9. *Especialidad Agropecuaria - Mención Tecnología de los Alimentos*

---

## 🌐 1. Portal Web Institucional (Frontend)
El portal web cuenta con un diseño institucional moderno, responsivo y adaptado a dispositivos móviles:

- **`index.html`**: Página de inicio con estadísticas en vivo (+1.900 alumnos, 65 profesores, 9 menciones), catálogo de especialidades, reseñas históricas (fundada en 1958) y accesos rápidos.
- **`censo.html`**: Formulario digital de preinscripción en 3 fases (Representante, Alumno, Mención y Documentos) conectado con FormSubmit y el correo institucional `e.t.icapitananselmobelloso@gmail.com`. Incluye módulo de consulta de estatus para los aspirantes.
- **`menciones.html`**: Pensum y plan de estudio detallado año por año (1° a 6° año) para las 9 menciones técnicas con filtro interactivo por áreas (Transporte, Industrial, Hidrocarburos, Agropecuaria).
- **`portal_consulta.html`**: Módulo web de validación de carnets digitales y consulta de credenciales mediante código QR.
- **`noticias.html`**: Cartelera informativa y comunicados oficiales.
- **`direccion.html`**: Organigrama directivo (Dirección, Subdirección Académica, Jefatura de Talleres, Control de Estudio).
- **`contacto.html`**: Canales de atención ciudadana, mapa institucional y formulario directo de consulta.
- **`css/estilos.css` & `js/main.js`**: Sistema de diseño unificado, animaciones, filtros y validaciones de archivos (máx. 3 MB).

---

## 🖥️ 2. Sistema Administrativo y de Control de Estudio (Escritorio PyQt6)

El sistema de escritorio permite una gestión exhaustiva de la institución mediante módulos interconectados:

1. **Dashboard / Resumen Ejecutivo (`panel_control.py`):**
   - Tarjetas de indicadores en tiempo real (Estudiantes, Profesores, Menciones, Censo, Carnets).
   - Tabla de distribución de cupos por mención.

2. **Módulo de Censo y Admisión con Citación Formal por Correo:**
   - Sincronización automática de formularios recibidos en Gmail vía IMAP (`procesar_censo.py`).
   - Visualización de fotos y recaudos de representante y alumno.
   - **Aprobación de Solicitud:** Emite automáticamente un correo formal al representante con la citación oficial, fecha, hora y recaudos físicos a consignar en el plantel para formalizar la inscripción.

3. **Gestión Integral de Estudiantes:**
   - Base de datos con soporte para las 1.932 plazas.
   - Filtros por mención, año (1° a 6°) y sección (A, B, C, D).
   - Edición en tiempo real directamente sobre la base de datos SQLite.

4. **Gestión del Claustro Docente (65 Profesores):**
   - Expediente de los 65 profesores, títulos de ingeniería/licenciatura, mención asignada y correo.

5. **Menciones y Pensum Oficial:**
   - Consulta y edición de las asignaturas técnicas y carga horaria semanal del ciclo básico y ciclo profesional.

6. **Horarios Semanales:**
   - Planificación de bloques de clase por día (Lunes a Viernes), taller/aula y profesor asignado.

7. **Registro y Carga de Notas:**
   - Calificaciones por lapso (1°, 2°, 3° y definitiva) con cálculo automatizado.

8. **Módulo de Carnetización Institucional (`modulo_carnetizacion.py`):**
   - Generación visual en alta resolución de carnets tamaño estándar CR-80 (85.6 x 54 mm @ 300 DPI).
   - **Anverso:** Cabecera tricolor venezolana, logo institucional, fotografía enmarcada, datos del alumno/profesor, mención, código correlativo y fecha de vencimiento.
   - **Reverso:** Código QR institucional que enlaza a la validación web, normas institucionales y firmas de Dirección y Control de Estudio.
   - Exportación a formato PNG e impresión directa.

9. **Gestión de Usuarios y Roles (`gestionar_usuarios.py`):**
   - Cuentas con roles diferenciados: `Administrador`, `Control de Estudio`, `Directivo` y `Profesor`.
   - Cuentas de acceso creadas para los 65 profesores.
   - Protección con clave master para operaciones críticas.

---

## 🚀 Puesta en Marcha

### Requisitos
- Linux / Windows / macOS
- Python 3.10+
- Entorno virtual con librerías: `PyQt6`, `pandas`, `beautifulsoup4`, `pillow`, `qrcode`, `reportlab`.

### Iniciar el Sistema de Escritorio
```bash
cd "/home/rafa/Escritorio/censo-escolar"
./iniciar_sistema.sh
```

### Credenciales Institucionales Predeterminadas
- **Administrador:** Usuario: `admin` | Clave: `admin2026*`
- **Control de Estudio:** Usuario: `controldeestudio` | Clave: `control2026*`
- **Dirección General:** Usuario: `direccion` | Clave: `direccion2026*`
- **Profesores (65 docentes):** Usuario: `prof_[iniciales][id]` (ej. `prof_josgon1`) | Clave: `EtiProf[id]*`
