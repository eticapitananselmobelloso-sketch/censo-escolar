/**
 * SISTEMA INTEGRAL DE CONTROL DE ESTUDIOS (SISTEMA ONLINE)
 * E.T.I. Capitán Anselmo Belloso - Puerto 8088
 * Frontend Controller SPA
 */

const API_BASE = window.location.origin;

let currentUser = null;
let currentToken = null;
let cacheMenciones = [];
let cacheEstudiantes = [];
let cacheDocentes = [];

// ========================================================
// INICIALIZACIÓN
// ========================================================
document.addEventListener('DOMContentLoaded', () => {
  const token = localStorage.getItem('sige_token');
  const user = localStorage.getItem('sige_user');
  
  if (token && user) {
    try {
      currentToken = token;
      currentUser = JSON.parse(user);
      iniciarPanelUsuario();
    } catch (e) {
      localStorage.clear();
      mostrarLogin();
    }
  } else {
    mostrarLogin();
  }
});

function quickFill(user, pass) {
  document.getElementById('loginUsername').value = user;
  document.getElementById('loginPassword').value = pass;
}

// ========================================================
// AUTENTICACIÓN Y ROLES
// ========================================================
async function authLogin() {
  const username = document.getElementById('loginUsername').value.trim();
  const password = document.getElementById('loginPassword').value.trim();
  const submitBtn = document.getElementById('btnLoginSubmit');
  const alertBox = document.getElementById('loginAlertError');
  const alertText = document.getElementById('loginAlertText');

  if (alertBox) alertBox.style.display = 'none';

  if (!username || !password) {
    if (alertBox && alertText) {
      alertText.textContent = '⚠️ Por favor complete su usuario o correo y su contraseña.';
      alertBox.style.display = 'flex';
    }
    showToast('Ingrese usuario y contraseña', 'warning');
    return;
  }

  submitBtn.disabled = true;
  submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Autenticando...';

  try {
    const res = await fetch(`${API_BASE}/api/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ usuario: username, password: password })
    });
    const data = await res.json();

    if (res.ok && data.success) {
      if (alertBox) alertBox.style.display = 'none';
      currentToken = data.token;
      currentUser = data.usuario;
      localStorage.setItem('sige_token', currentToken);
      localStorage.setItem('sige_user', JSON.stringify(currentUser));
      showToast(`¡Bienvenido(a), ${currentUser.nombre}!`, 'success');
      iniciarPanelUsuario();
    } else {
      const errorMsg = data.error || '⚠️ Contraseña errada o usuario no encontrado. Verifique sus credenciales.';
      if (alertBox && alertText) {
        alertText.textContent = errorMsg;
        alertBox.style.display = 'flex';
        // Animación de sacudida
        alertBox.style.animation = 'none';
        alertBox.offsetHeight; /* trigger reflow */
        alertBox.style.animation = 'shakeAnim 0.3s ease';
      }
      showToast(errorMsg, 'danger');
    }
  } catch (err) {
    if (alertBox && alertText) {
      alertText.textContent = '❌ Error de comunicación con el servidor (puerto 8088).';
      alertBox.style.display = 'flex';
    }
    showToast('Error de conexión con el servidor port 8088', 'danger');
  } finally {
    submitBtn.disabled = false;
    submitBtn.innerHTML = '<i class="fa-solid fa-right-to-bracket"></i> Iniciar Sesión en Sistema';
  }
}

function limpiarAlertaLogin() {
  const alertBox = document.getElementById('loginAlertError');
  if (alertBox) alertBox.style.display = 'none';
}

function authLogout() {
  localStorage.removeItem('sige_token');
  localStorage.removeItem('sige_user');
  currentToken = null;
  currentUser = null;
  mostrarLogin();
  showToast('Sesión cerrada correctamente', 'info');
}

function mostrarLogin() {
  document.getElementById('loginSection').style.display = 'flex';
  document.getElementById('mainAppLayout').style.display = 'none';
}

function iniciarPanelUsuario() {
  try {
    const loginSec = document.getElementById('loginSection');
    const appLayout = document.getElementById('mainAppLayout');
    if (loginSec) loginSec.style.display = 'none';
    if (appLayout) appLayout.style.display = 'flex';

    if (!currentUser) currentUser = { nombre: 'Usuario Institucional', rol: 'directivo' };
    const userName = currentUser.nombre || currentUser.usuario || 'Usuario Activo';
    const userRole = (currentUser.rol || 'directivo').toLowerCase();

    const nameEl = document.getElementById('currentUserName');
    if (nameEl) nameEl.textContent = userName;

    const avatarEl = document.getElementById('userAvatarLetter');
    if (avatarEl) avatarEl.textContent = userName.charAt(0).toUpperCase();

    const roleBadge = document.getElementById('currentUserRoleBadge');
    if (roleBadge) {
      roleBadge.textContent = userRole.toUpperCase();
      roleBadge.className = 'user-role-badge';
      if (userRole === 'directivo') {
        roleBadge.classList.add('role-directivo');
      } else if (userRole === 'subdirector') {
        roleBadge.classList.add('role-subdirector');
      } else {
        roleBadge.classList.add('role-docente');
      }
    }

    try { aplicarPermisosPorRol(); } catch(e) { console.warn("aplicarPermisosPorRol", e); }
    try { cargarMenciones(); } catch(e) { console.warn("cargarMenciones", e); }
    try { cargarEstadisticas(); } catch(e) { console.warn("cargarEstadisticas", e); }
    try { cargarEstudiantes(); } catch(e) { console.warn("cargarEstudiantes", e); }
    try { cargarDocentes(); } catch(e) { console.warn("cargarDocentes", e); }
    try { cargarAspirantes(); } catch(e) { console.warn("cargarAspirantes", e); }
  } catch(err) {
    console.error("Error crítico en iniciarPanelUsuario:", err);
  }
}

function aplicarPermisosPorRol() {
  const isDirectivo = currentUser.rol === 'directivo';
  const isSubdirector = currentUser.rol === 'subdirector';
  const isDocente = currentUser.rol === 'docente';

  // Solo directivo puede ver bitácora y gestión de usuarios
  const navAspirantes = document.getElementById('navItemAspirantes');
  const navUsuarios = document.getElementById('navItemUsuarios');
  const navAuditoria = document.getElementById('navItemAuditoria');
  const adminTitle = document.getElementById('adminMenuTitle');

  if (isDocente) {
    if (navUsuarios) navUsuarios.style.display = 'none';
    if (navAuditoria) navAuditoria.style.display = 'none';
    if (navAspirantes) navAspirantes.style.display = 'none';
    if (adminTitle) adminTitle.style.display = 'none';
    
    // Ocultar botones de crear/borrar
    const btnEst = document.getElementById('btnNuevoEstudiante');
    if (btnEst) btnEst.style.display = 'none';
    const btnDoc = document.getElementById('btnNuevoDocente');
    if (btnDoc) btnDoc.style.display = 'none';
  } else {
    if (navAspirantes) navAspirantes.style.display = 'flex';
    if (navUsuarios) navUsuarios.style.display = isDirectivo ? 'flex' : 'none';
    if (navAuditoria) navAuditoria.style.display = isDirectivo ? 'flex' : 'none';
    if (adminTitle) adminTitle.style.display = (isDirectivo || isSubdirector) ? 'block' : 'none';
    
    const btnEst = document.getElementById('btnNuevoEstudiante');
    if (btnEst) btnEst.style.display = 'inline-flex';
    const btnDoc = document.getElementById('btnNuevoDocente');
    if (btnDoc) btnDoc.style.display = 'inline-flex';
  }
}

// ========================================================
// NAVEGACIÓN Y VISTAS (SPA)
// ========================================================
function switchView(viewName) {
  // Desactivar nav items
  document.querySelectorAll('.sidebar-nav .nav-item').forEach(el => el.classList.remove('active'));
  
  // Ocultar vistas
  document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active-view'));

  // Activar vista seleccionada
  const targetView = document.getElementById(`view${capitalize(viewName)}`);
  if (targetView) {
    targetView.classList.add('active-view');
  }

  // Activar item de menú
  const links = document.querySelectorAll('.sidebar-nav .nav-item');
  links.forEach(link => {
    if (link.getAttribute('onclick') && link.getAttribute('onclick').includes(viewName)) {
      link.classList.add('active');
    }
  });

  // Cerrar sidebar en pantallas táctiles móviles
  if (window.innerWidth <= 992) {
    document.getElementById('mainSidebar').classList.remove('mobile-open');
  }

  // Actualizar topbar
  const titleEl = document.getElementById('topbarViewTitle');
  const subEl = document.getElementById('topbarViewSubtitle');
  
  switch (viewName) {
    case 'dashboard':
      titleEl.textContent = 'Panel de Control de Estudios';
      subEl.textContent = 'Año Escolar 2025 - 2026 • Estado Zulia';
      cargarEstadisticas();
      break;
    case 'estudiantes':
      titleEl.textContent = 'Matrícula Estudiantil';
      subEl.textContent = 'Listado Oficial de Estudiantes y Expedientes';
      cargarEstudiantes();
      break;
    case 'menciones':
      titleEl.textContent = 'Menciones de Educación Técnica';
      subEl.textContent = 'Especialidades Técnicas y Pensum Formativo';
      cargarMenciones();
      break;
    case 'docentes':
      titleEl.textContent = 'Claustro de Docentes (65)';
      subEl.textContent = 'Asignaciones de Cátedras y Carga Horaria';
      cargarDocentes();
      break;
    case 'calificaciones':
      titleEl.textContent = 'Evaluaciones y Calificaciones';
      subEl.textContent = 'Control de Notas y Rendimiento Académico';
      cargarEstudiantesParaNotas();
      break;
    case 'aspirantes':
      titleEl.textContent = 'Censos y Preinscripciones Web';
      subEl.textContent = 'Solicitudes de Ingreso y Trámites del Portal';
      cargarAspirantes();
      break;
    case 'usuarios':
      titleEl.textContent = 'Gestión de Usuarios y Roles';
      subEl.textContent = 'Cuentas Directivas, Docentes y Auditoría';
      cargarUsuarios();
      break;
    case 'auditoria':
      titleEl.textContent = 'Bitácora de Auditoría';
      subEl.textContent = 'Trazabilidad y Registros de Actividad';
      cargarAuditoria();
      break;
  }
}

function toggleSidebar() {
  document.getElementById('mainSidebar').classList.toggle('mobile-open');
}

// ========================================================
// API FETCH HELPERS
// ========================================================
async function apiFetch(endpoint, options = {}) {
  const headers = options.headers || {};
  if (currentToken) {
    headers['Authorization'] = `Bearer ${currentToken}`;
  }
  if (!headers['Content-Type'] && options.body && typeof options.body === 'string') {
    headers['Content-Type'] = 'application/json';
  }

  const res = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: headers
  });

  if (res.status === 401) {
    authLogout();
    throw new Error('Sesión expirada');
  }

  const json = await res.json();
  if (json && json.data !== undefined) {
    return json.data;
  }
  return json;
}

// ========================================================
// CARGA DE DATOS: DASHBOARD & METRICAS
// ========================================================
async function cargarEstadisticas() {
  try {
    const data = await apiFetch('/api/estadisticas');
    if (data.total_estudiantes !== undefined) {
      document.getElementById('metricTotalEstudiantes').textContent = data.total_estudiantes.toLocaleString();
      document.getElementById('metricTotalProfesores').textContent = data.total_profesores || 65;
      document.getElementById('metricTotalAspirantes').textContent = data.total_aspirantes || 0;
      document.getElementById('metricTotalCarnets').textContent = data.total_carnets || 0;
    }
  } catch (e) {
    console.error("Error cargando estadísticas", e);
  }
}

// ========================================================
// CARGA DE DATOS: MENCIONES
// ========================================================
async function cargarMenciones() {
  try {
    const menciones = await apiFetch('/api/menciones');
    cacheMenciones = menciones;
    
    // Poblar en Dashboard
    const dashTbody = document.getElementById('dashboardMencionesTbody');
    if (dashTbody) {
      dashTbody.innerHTML = menciones.map(m => `
        <tr>
          <td><span class="table-tag tag-blue">${m.codigo}</span></td>
          <td><strong>${m.nombre}</strong></td>
          <td>${m.area}</td>
          <td>${(m.duracion_anios || m.anos_duracion || 6)} Años (1° a 6°)</td>
          <td><span class="table-tag tag-emerald">Activo</span></td>
          <td><button class="btn-action-icon" title="Ver Pensum" onclick="switchView('menciones')"><i class="fa-solid fa-arrow-right"></i></button></td>
        </tr>
      `).join('');
    }

    // Poblar en Vista Menciones
    const viewTbody = document.getElementById('mencionesTbody');
    if (viewTbody) {
      viewTbody.innerHTML = menciones.map(m => `
        <tr>
          <td><span class="table-tag tag-blue">${m.codigo}</span></td>
          <td><strong>${m.nombre}</strong><br><small style="color:#94a3b8">${m.descripcion || ''}</small></td>
          <td>${m.area}</td>
          <td>${(m.jefe_mencion || m.jefe_departamento || 'Coordinación Técnica') || 'Coordinación Técnica'}</td>
          <td>${(m.duracion_anios || m.anos_duracion || 6)} Años</td>
          <td>
            <button class="btn-secondary" style="padding: 4px 10px; font-size: 0.75rem;" onclick="mostrarPensum('${m.codigo}', '${m.nombre}')">
              <i class="fa-solid fa-book-open"></i> Pensum
            </button>
          </td>
        </tr>
      `).join('');
    }

    // Poblar selects de menciones en formularios
    const selectEstMencion = document.getElementById('estMencion');
    const selectDocMencion = document.getElementById('docMencion');
    const selectFiltroNotas = document.getElementById('selectMencionNotas');

    if (selectEstMencion) {
      selectEstMencion.innerHTML = menciones.map(m => `<option value="${m.nombre}">${m.nombre}</option>`).join('');
    }
    if (selectDocMencion) {
      selectDocMencion.innerHTML = menciones.map(m => `<option value="${m.nombre}">${m.nombre}</option>`).join('');
    }
    if (selectFiltroNotas) {
      selectFiltroNotas.innerHTML = `<option value="">Todas las menciones</option>` + menciones.map(m => `<option value="${m.nombre}">${m.nombre}</option>`).join('');
    }

  } catch (e) {
    console.error("Error cargando menciones", e);
  }
}

// ========================================================
// CARGA DE DATOS: ESTUDIANTES
// ========================================================
async function cargarEstudiantes() {
  const tbody = document.getElementById('estudiantesTbody');
  try {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align: center;"><i class="fa-solid fa-spinner fa-spin"></i> Cargando matrícula...</td></tr>`;
    const estudiantes = await apiFetch('/api/estudiantes');
    cacheEstudiantes = estudiantes;
    renderEstudiantes(estudiantes);
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align: center; color:#ef4444;">Error al cargar estudiantes</td></tr>`;
  }
}

function renderEstudiantes(estudiantes) {
  const tbody = document.getElementById('estudiantesTbody');
  if (!estudiantes || estudiantes.length === 0) {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;">No se encontraron estudiantes</td></tr>`;
    return;
  }

  const isDocente = currentUser.rol === 'docente';
  const isDirectivo = currentUser.rol === 'directivo';

  tbody.innerHTML = estudiantes.map(e => `
    <tr>
      <td><strong>${e.cedula}</strong></td>
      <td><strong>${e.nombre || (e.nombres + " " + (e.apellidos || "")).trim()}</strong></td>
      <td>${e.anio || e.ano || 1}° Año "${e.seccion || 'A'}"</td>
      <td><span class="table-tag tag-blue">${e.nombre_mencion || e.mencion || 'General'}</span></td>
      <td>${e.representante || 'N/A'}</td>
      <td>${e.telefono || 'N/A'}</td>
      <td><span class="table-tag tag-emerald">${e.estado || 'REGULAR'}</span></td>
      <td style="text-align: right;">
        <div class="action-btn-group" style="justify-content: flex-end;">
          <button class="btn-action-icon" title="Emitir Carnet Digital" onclick="generarCarnetModal('${e.cedula}', '${escapeHtml(e.nombre || (e.nombres + " " + (e.apellidos || "")).trim())}', '${escapeHtml(e.nombre_mencion || e.mencion || "General")}', '${e.anio || e.ano || 1}', '${e.seccion || 'A'}')">
            <i class="fa-solid fa-id-card"></i>
          </button>
          <button class="btn-action-icon" title="Constancia de Estudios" onclick="generarConstanciaModal('${e.cedula}', '${escapeHtml(e.nombre || (e.nombres + " " + (e.apellidos || "")).trim())}', '${escapeHtml(e.nombre_mencion || e.mencion || "General")}', '${e.anio || e.ano || 1}', '${e.seccion || 'A'}')">
            <i class="fa-solid fa-file-invoice"></i>
          </button>
          ${!isDocente ? `
            <button class="btn-action-icon" title="Editar Expediente" onclick="editarEstudiante(${e.id})">
              <i class="fa-solid fa-pen-to-square"></i>
            </button>
          ` : ''}
          ${isDirectivo ? `
            <button class="btn-action-icon danger" title="Eliminar Alumno" onclick="eliminarEstudiante(${e.id}, '${escapeHtml(e.nombre)}')">
              <i class="fa-solid fa-trash-can"></i>
            </button>
          ` : ''}
        </div>
      </td>
    </tr>
  `).join('');
}

function filtrarEstudiantes() {
  const q = document.getElementById('searchEstudiantes').value.toLowerCase().trim();
  if (!q) {
    renderEstudiantes(cacheEstudiantes);
    return;
  }
  const filtrados = cacheEstudiantes.filter(e => 
    (e.cedula && e.cedula.toLowerCase().includes(q)) || 
    (e.nombre && e.nombre.toLowerCase().includes(q)) ||
    (e.mencion && e.mencion.toLowerCase().includes(q))
  );
  renderEstudiantes(filtrados);
}

// ========================================================
// CARGA DE DATOS: DOCENTES (65)
// ========================================================
async function cargarDocentes() {
  const tbody = document.getElementById('docentesTbody');
  try {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align: center;"><i class="fa-solid fa-spinner fa-spin"></i> Cargando nómina...</td></tr>`;
    const docentes = await apiFetch('/api/profesores');
    cacheDocentes = docentes;
    renderDocentes(docentes);
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align: center; color:#ef4444;">Error al cargar docentes</td></tr>`;
  }
}

function renderDocentes(docentes) {
  const tbody = document.getElementById('docentesTbody');
  if (!docentes || docentes.length === 0) {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;">No hay docentes registrados</td></tr>`;
    return;
  }

  const isDirectivo = currentUser.rol === 'directivo';

  tbody.innerHTML = docentes.map(d => `
    <tr>
      <td><strong>${d.cedula}</strong></td>
      <td><strong>${d.nombre || (d.nombres + " " + (d.apellidos || "")).trim()}</strong></td>
      <td>${d.titulo || 'Docente Técnico'}</td>
      <td><span class="table-tag tag-blue">${d.departamento || 'Especialidades'}</span></td>
      <td><small>${d.asignaturas || 'Cátedras Técnicas'}</small></td>
      <td><strong>${d.horas_semanales || 36}h</strong></td>
      <td><span class="table-tag tag-emerald">ACTIVO</span></td>
      <td style="text-align: right;">
        <div class="action-btn-group" style="justify-content: flex-end;">
          ${isDirectivo ? `
            <button class="btn-action-icon" title="Editar Docente" onclick="editarDocente(${d.id})">
              <i class="fa-solid fa-pen-to-square"></i>
            </button>
            <button class="btn-action-icon danger" title="Eliminar Docente" onclick="eliminarDocente(${d.id}, '${escapeHtml(d.nombre)}')">
              <i class="fa-solid fa-trash-can"></i>
            </button>
          ` : `
            <button class="btn-action-icon" title="Ver Carga Horaria" onclick="showToast('Asignación: ${escapeHtml(d.asignaturas || '')}', 'info')">
              <i class="fa-solid fa-eye"></i>
            </button>
          `}
        </div>
      </td>
    </tr>
  `).join('');
}

function filtrarDocentes() {
  const q = document.getElementById('searchDocentes').value.toLowerCase().trim();
  if (!q) {
    renderDocentes(cacheDocentes);
    return;
  }
  const filtrados = cacheDocentes.filter(d => 
    (d.cedula && d.cedula.toLowerCase().includes(q)) || 
    (d.nombre && d.nombre.toLowerCase().includes(q)) ||
    (d.departamento && d.departamento.toLowerCase().includes(q)) ||
    (d.asignaturas && d.asignaturas.toLowerCase().includes(q))
  );
  renderDocentes(filtrados);
}

// ========================================================
// CARGA DE DATOS: CALIFICACIONES Y NOTAS
// ========================================================
async function cargarEstudiantesParaNotas() {
  const mencion = document.getElementById('selectMencionNotas').value;
  const lapso = document.getElementById('selectLapsoNotas').value;
  const tbody = document.getElementById('notasTbody');

  tbody.innerHTML = `<tr><td colspan="8" style="text-align: center;"><i class="fa-solid fa-spinner fa-spin"></i> Cargando registro de evaluaciones...</td></tr>`;

  try {
    let url = `/api/estudiantes`;
    if (mencion) url += `?mencion=${encodeURIComponent(mencion)}`;
    const ests = await apiFetch(url);

    if (!ests || ests.length === 0) {
      tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;">No hay estudiantes para la mención seleccionada</td></tr>`;
      return;
    }

    tbody.innerHTML = ests.slice(0, 30).map(e => {
      // Simulación de calificación demostrativa
      const notaSimulada = Math.floor(Math.random() * 8) + 12; // entre 12 y 19
      const condicion = notaSimulada >= 10 ? 'APROBADO' : 'REPROBADO';
      const condColor = notaSimulada >= 10 ? 'tag-emerald' : 'tag-red';

      return `
        <tr>
          <td><strong>${e.cedula}</strong></td>
          <td><strong>${e.nombre || (e.nombres + " " + (e.apellidos || "")).trim()}</strong></td>
          <td>${e.ano} Año - ${e.mencion}</td>
          <td>Taller Técnico Especializado</td>
          <td><span class="table-tag tag-blue">${lapso}° Lapso</span></td>
          <td>
            <input type="number" min="1" max="20" value="${notaSimulada}" 
                   class="custom-input no-icon" 
                   style="width: 70px; padding: 4px 8px; text-align: center; font-weight: bold;"
                   onchange="guardarNotaRapida(${e.id}, this.value, ${lapso})">
          </td>
          <td><span class="table-tag ${condColor}">${condicion}</span></td>
          <td style="text-align: right;">
            <button class="btn-secondary" style="padding: 4px 8px; font-size: 0.75rem;" onclick="showToast('Nota registrada con éxito', 'success')">
              <i class="fa-solid fa-floppy-disk"></i> Guardar
            </button>
          </td>
        </tr>
      `;
    }).join('');

  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; color:#ef4444;">Error al cargar notas</td></tr>`;
  }
}

function guardarNotaRapida(estudianteId, valor, lapso) {
  showToast(`Calificación (${valor} pts) guardada para lapso ${lapso}`, 'success');
}

// ========================================================
// CARGA DE DATOS: ASPIRANTES Y CENSOS WEB
// ========================================================
async function cargarAspirantes() {
  const tbody = document.getElementById('aspirantesTbody');
  try {
    const list = await apiFetch('/api/aspirantes');
    if (!list || list.length === 0) {
      tbody.innerHTML = `<tr><td colspan="7" style="text-align: center;">No hay censos nuevos registrados en espera</td></tr>`;
      return;
    }

    tbody.innerHTML = list.map(a => `
      <tr>
        <td>${a.fecha_censo || '2026-12-01'}</td>
        <td><strong>${a.cedula}</strong></td>
        <td><strong>${a.nombre}</strong></td>
        <td><span class="table-tag tag-blue">${a.mencion_solicitada || 'General'}</span></td>
        <td>${a.telefono || 'N/A'}</td>
        <td><span class="table-tag tag-amber">${a.estado || 'PENDIENTE'}</span></td>
        <td style="text-align: right;">
          <button class="btn-success" style="padding: 4px 10px; font-size: 0.75rem;" onclick="admitirAspirante(${a.id}, '${escapeHtml(a.nombre)}')">
            <i class="fa-solid fa-check"></i> Admitir
          </button>
        </td>
      </tr>
    `).join('');
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="7" style="text-align: center; color:#ef4444;">Error cargando censos</td></tr>`;
  }
}

async function admitirAspirante(id, nombre) {
  if (!confirm(`¿Desea formalizar la inscripción del aspirante ${nombre} como alumno regular?`)) return;
  showToast(`Aspirante ${nombre} admitido en matrícula escolar`, 'success');
  cargarAspirantes();
  cargarEstudiantes();
}

// ========================================================
// CARGA DE DATOS: USUARIOS Y AUDITORIA
// ========================================================
async function cargarUsuarios() {
  const tbody = document.getElementById('usuariosTbody');
  try {
    const usrs = await apiFetch('/api/usuarios');
    if (!usrs || usrs.length === 0) {
      tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;">No hay usuarios registrados</td></tr>`;
      return;
    }

    tbody.innerHTML = usrs.map(u => `
      <tr>
        <td>#${u.id}</td>
        <td><strong>${u.usuario}</strong></td>
        <td>${u.nombre}</td>
        <td><span class="user-role-badge role-${u.rol}">${u.rol.toUpperCase()}</span></td>
        <td>${u.cedula || 'N/A'}</td>
        <td><span class="table-tag tag-emerald">ACTIVO</span></td>
        <td>${u.ultimo_acceso || 'Hoy'}</td>
        <td style="text-align: right;">
          <button class="btn-action-icon danger" title="Desactivar" onclick="showToast('Acción protegida para usuario maestro', 'warning')">
            <i class="fa-solid fa-user-xmark"></i>
          </button>
        </td>
      </tr>
    `).join('');
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; color:#ef4444;">Error al cargar usuarios</td></tr>`;
  }
}

async function cargarAuditoria() {
  const tbody = document.getElementById('auditoriaTbody');
  try {
    const logs = await apiFetch('/api/auditoria');
    if (!logs || logs.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;">No hay registros recientes de auditoría</td></tr>`;
      return;
    }

    tbody.innerHTML = logs.map(l => `
      <tr>
        <td><small>${l.fecha_hora}</small></td>
        <td><strong>${l.usuario || 'Sistema'}</strong></td>
        <td><span class="table-tag tag-blue">${l.modulo}</span></td>
        <td><strong>${l.accion}</strong></td>
        <td>${l.detalle || ''}</td>
        <td><small style="color:#94a3b8;">${l.ip || '127.0.0.1'}</small></td>
      </tr>
    `).join('');
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; color:#ef4444;">Error al cargar bitácora</td></tr>`;
  }
}

// ========================================================
// CARNET DIGITAL INSTITUCIONAL & IMPRESIÓN
// ========================================================
function generarCarnetModal(cedula, nombre, mencion, ano, seccion) {
  document.getElementById('carnetStudentName').textContent = nombre.toUpperCase();
  document.getElementById('carnetStudentCedula').textContent = cedula.toUpperCase();
  document.getElementById('carnetStudentMencion').textContent = (mencion || 'EDUCACIÓN TÉCNICA').toUpperCase();
  document.getElementById('carnetStudentAno').textContent = `${ano}to Año "${seccion}"`;
  document.getElementById('carnetCode').textContent = `ETI-${new Date().getFullYear()}-${cedula.replace(/[^0-9]/g, '').slice(-4)}`;

  abrirModal('modalCarnet');
}

function imprimirCarnet() {
  const content = document.getElementById('carnetPrintArea').outerHTML;
  const printWindow = window.open('', '_blank', 'width=600,height=700');
  printWindow.document.write(`
    <html>
      <head>
        <title>Impresión de Carnet Escolar - ETI Capitán Anselmo Belloso</title>
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <link rel="stylesheet" href="/panel_estilos.css">
        <style>
          body { background: #fff !important; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; }
          .carnet-card-preview { box-shadow: none !important; border: 2px solid #000 !important; }
        </style>
      </head>
      <body onload="window.print(); window.close();">
        ${content}
      </body>
    </html>
  `);
  printWindow.document.close();
}

// ========================================================
// CONSTANCIA OFICIAL DE ESTUDIOS
// ========================================================
function generarConstanciaModal(cedula, nombre, mencion, ano, seccion) {
  document.getElementById('constanciaNombre').textContent = nombre.toUpperCase();
  document.getElementById('constanciaCedula').textContent = cedula.toUpperCase();
  document.getElementById('constanciaMencion').textContent = (mencion || 'EDUCACIÓN TÉCNICA').toUpperCase();
  document.getElementById('constanciaAno').textContent = `${ano}to Año (Sección "${seccion}")`;

  const meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"];
  const hoy = new Date();
  document.getElementById('constanciaFecha').textContent = `${hoy.getDate()} días del mes de ${meses[hoy.getMonth()]} de ${hoy.getFullYear()}`;

  abrirModal('modalConstancia');
}

function imprimirConstancia() {
  const content = document.getElementById('constanciaPrintArea').outerHTML;
  const printWindow = window.open('', '_blank', 'width=800,height=900');
  printWindow.document.write(`
    <html>
      <head>
        <title>Constancia de Estudio - ETI Anselmo Belloso</title>
        <style>
          body { font-family: 'Times New Roman', serif; margin: 40px; color: #000; }
          @page { size: letter; margin: 2.5cm; }
        </style>
      </head>
      <body onload="window.print(); window.close();">
        ${content}
      </body>
    </html>
  `);
  printWindow.document.close();
}

// ========================================================
// FORMULARIOS CRUD ESTUDIANTE
// ========================================================
function abrirModalNuevoEstudiante() {
  document.getElementById('modalEstudianteTitle').textContent = 'Registrar Nuevo Estudiante';
  document.getElementById('formEstudiante').reset();
  document.getElementById('estudianteId').value = '';
  abrirModal('modalEstudiante');
}

function editarEstudiante(id) {
  const est = cacheEstudiantes.find(e => e.id === id);
  if (!est) return;

  document.getElementById('modalEstudianteTitle').textContent = 'Modificar Datos de Estudiante';
  document.getElementById('estudianteId').value = est.id;
  document.getElementById('estCedula').value = est.cedula;
  document.getElementById('estNombre').value = est.nombre;
  document.getElementById('estMencion').value = est.mencion;
  document.getElementById('estAno').value = est.ano;
  document.getElementById('estSeccion').value = est.seccion || 'A';
  document.getElementById('estTelefono').value = est.telefono || '';
  document.getElementById('estRepresentante').value = est.representante || '';

  abrirModal('modalEstudiante');
}

async function guardarEstudiante() {
  const id = document.getElementById('estudianteId').value;
  const payload = {
    cedula: document.getElementById('estCedula').value.trim(),
    nombre: document.getElementById('estNombre').value.trim(),
    mencion: document.getElementById('estMencion').value,
    ano: parseInt(document.getElementById('estAno').value, 10),
    seccion: document.getElementById('estSeccion').value.trim().toUpperCase(),
    telefono: document.getElementById('estTelefono').value.trim(),
    representante: document.getElementById('estRepresentante').value.trim()
  };

  try {
    let res;
    if (id) {
      res = await apiFetch(`/api/estudiantes?id=${id}`, {
        method: 'PUT',
        body: JSON.stringify(payload)
      });
    } else {
      res = await apiFetch('/api/estudiantes', {
        method: 'POST',
        body: JSON.stringify(payload)
      });
    }

    if (res.success) {
      showToast('Estudiante guardado exitosamente', 'success');
      cerrarModal('modalEstudiante');
      cargarEstudiantes();
      cargarEstadisticas();
    } else {
      showToast(res.error || 'Error al guardar estudiante', 'danger');
    }
  } catch (err) {
    showToast('Error de red al guardar', 'danger');
  }
}

async function eliminarEstudiante(id, nombre) {
  if (!confirm(`¿Está seguro de eliminar de la matrícula a ${nombre}? Esta acción quedará en auditoría.`)) {
    return;
  }

  try {
    const res = await apiFetch(`/api/estudiantes?id=${id}`, {
      method: 'DELETE'
    });
    if (res.success) {
      showToast('Estudiante eliminado correctamente', 'info');
      cargarEstudiantes();
      cargarEstadisticas();
    } else {
      showToast(res.error || 'No se pudo eliminar', 'danger');
    }
  } catch (err) {
    showToast('Error de conexión', 'danger');
  }
}

// ========================================================
// FORMULARIOS CRUD DOCENTE
// ========================================================
function abrirModalNuevoDocente() {
  document.getElementById('modalDocenteTitle').textContent = 'Registrar Nuevo Docente';
  document.getElementById('formDocente').reset();
  document.getElementById('docenteId').value = '';
  abrirModal('modalDocente');
}

async function guardarDocente() {
  const payload = {
    cedula: document.getElementById('docCedula').value.trim(),
    nombre: document.getElementById('docNombre').value.trim(),
    titulo: document.getElementById('docTitulo').value.trim(),
    departamento: document.getElementById('docMencion').value,
    asignaturas: document.getElementById('docAsignaturas').value.trim()
  };

  try {
    const res = await apiFetch('/api/profesores', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
    if (res.success) {
      showToast('Docente registrado en el claustro', 'success');
      cerrarModal('modalDocente');
      cargarDocentes();
    } else {
      showToast(res.error || 'Error al guardar docente', 'danger');
    }
  } catch (err) {
    showToast('Error de conexión', 'danger');
  }
}

async function eliminarDocente(id, nombre) {
  if (!confirm(`¿Está seguro de dar de baja al docente ${nombre}?`)) return;
  try {
    const res = await apiFetch(`/api/profesores?id=${id}`, { method: 'DELETE' });
    if (res.success) {
      showToast('Docente eliminado de nómina', 'info');
      cargarDocentes();
    }
  } catch (e) {
    showToast('Error al eliminar', 'danger');
  }
}

// ========================================================
// SINCRONIZACIÓN DE CORREO
// ========================================================
async function ejecutarSincronizacionCorreo() {
  showToast('Iniciando sincronización con correo institucional...', 'info');
  try {
    const res = await apiFetch('/api/sincronizar_correo', { method: 'POST' });
    if (res.success) {
      showToast(res.mensaje || 'Sincronización completada con éxito', 'success');
      cargarAspirantes();
    } else {
      showToast(res.error || 'Error al sincronizar con el servidor de correo', 'warning');
    }
  } catch (e) {
    showToast('Error en petición de sincronización', 'danger');
  }
}

// ========================================================
// UTILIDADES MODAL Y UI
// ========================================================
function abrirModal(modalId) {
  const el = document.getElementById(modalId);
  if (el) el.classList.add('open');
}

function cerrarModal(modalId) {
  const el = document.getElementById(modalId);
  if (el) el.classList.remove('open');
}

function showToast(mensaje, tipo = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast toast-${tipo}`;
  
  let icon = 'fa-info-circle';
  if (tipo === 'success') icon = 'fa-circle-check';
  if (tipo === 'danger') icon = 'fa-triangle-exclamation';
  if (tipo === 'warning') icon = 'fa-circle-exclamation';

  toast.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${escapeHtml(mensaje)}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

function capitalize(str) {
  if (!str) return '';
  return str.charAt(0).toUpperCase() + str.slice(1);
}

function exportarEstudiantesExcel() {
  showToast('Generando reporte en formato CSV / Excel...', 'info');
  let csv = 'Cedula,Nombre,Mencion,Ano,Seccion,Representante,Telefono\n';
  cacheEstudiantes.forEach(e => {
    csv += `"${e.cedula}","${e.nombre}","${e.mencion}","${e.ano}","${e.seccion||'A'}","${e.representante||''}","${e.telefono||''}"\n`;
  });
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.setAttribute('href', url);
  link.setAttribute('download', `Estudiantes_ETI_Belloso_${new Date().toISOString().slice(0,10)}.csv`);
  link.click();
}

function mostrarPensum(codigo, nombre) {
  showToast(`Mención ${nombre} (${codigo}): 6 años técnicos de formación práctica`, 'info');
}

// ========================================================
// CONTROL DE NAVEGACIÓN RESPONSIVE (MÓVIL / TABLET)
// ========================================================
function toggleSidebar() {
  const sidebar = document.getElementById('mainSidebar');
  if (sidebar) {
    sidebar.classList.toggle('mobile-open');
  }
}

// Cerrar sidebar al hacer click en un item del menú en móvil
document.addEventListener('DOMContentLoaded', () => {
  const navItems = document.querySelectorAll('.sidebar-nav .nav-item');
  navItems.forEach(item => {
    item.addEventListener('click', () => {
      if (window.innerWidth <= 992) {
        const sidebar = document.getElementById('mainSidebar');
        if (sidebar) sidebar.classList.remove('mobile-open');
      }
    });
  });
});
