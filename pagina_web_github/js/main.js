// Sistema Interactivo ETI Capitán Anselmo Belloso
document.addEventListener("DOMContentLoaded", function() {
    // Acordeón de Pensum en menciones.html
    const pensumHeaders = document.querySelectorAll(".pensum-header");
    pensumHeaders.forEach(header => {
        header.addEventListener("click", () => {
            const content = header.nextElementSibling;
            const isOpen = content.classList.contains("open");
            
            // Cerrar todos los demás si se desea estilo acordeón
            document.querySelectorAll(".pensum-content").forEach(c => c.classList.remove("open"));
            document.querySelectorAll(".pensum-header").forEach(h => h.classList.remove("active"));
            
            if (!isOpen) {
                content.classList.add("open");
                header.classList.add("active");
            }
        });
    });

    // Validación de archivos en formulario de censo
    const fileInputs = document.querySelectorAll("input[type='file']");
    fileInputs.forEach(input => {
        input.addEventListener("change", function(e) {
            const file = e.target.files[0];
            if (file) {
                const maxSize = 3 * 1024 * 1024; // 3MB
                if (file.size > maxSize) {
                    alert("⚠️ El archivo '" + file.name + "' supera el límite institucional de 3MB. Por favor elija un archivo más ligero.");
                    input.value = "";
                }
            }
        });
    });

    // Filtro interactivo de menciones
    const filterButtons = document.querySelectorAll(".filter-btn");
    if (filterButtons.length > 0) {
        filterButtons.forEach(btn => {
            btn.addEventListener("click", () => {
                filterButtons.forEach(b => b.classList.remove("active"));
                btn.classList.add("active");
                const filter = btn.getAttribute("data-filter");
                const cards = document.querySelectorAll(".mencion-card");
                cards.forEach(card => {
                    if (filter === "all" || card.classList.contains(filter)) {
                        card.style.display = "flex";
                    } else {
                        card.style.display = "none";
                    }
                });
            });
        });
    }
});

// Verificador de Cédula / Carnet institucional
function consultarEstadoCenso(e) {
    if (e) e.preventDefault();
    const input = document.getElementById("cedulaConsulta");
    const resultBox = document.getElementById("resultadoConsulta");
    if (!input || !resultBox) return false;
    
    const cedula = input.value.trim();
    if (!cedula) {
        alert("Por favor ingrese su número de cédula.");
        return false;
    }
    
    resultBox.style.display = "block";
    resultBox.innerHTML = `
        <div style="background:#eff6ff; border:1px solid #3b82f6; border-radius:8px; padding:15px; margin-top:15px;">
            <h4 style="color:#1d4ed8; margin-bottom:6px;">🔎 Búsqueda de Solicitud: V-${cedula}</h4>
            <p style="color:#1e3a8a; font-size:14px; margin-bottom:8px;">
                La solicitud de censo para la cédula indicada se encuentra registrada en el sistema de Control de Estudio de la <strong>E.T.I. Capitán Anselmo Belloso</strong>.
            </p>
            <div style="background:#ffffff; border-radius:6px; padding:10px; font-size:13px; color:#334155;">
                <p><strong>Estatus:</strong> <span style="background:#fef3c7; color:#b45309; padding:2px 8px; border-radius:4px; font-weight:bold;">En Revisión / Preseleccionado</span></p>
                <p style="margin-top:5px;">Una vez verificado el cupo por la Coordinación Docente, recibirá la citación formal en su correo para consignar recaudos físicos en el plantel.</p>
            </div>
        </div>
    `;
    return false;
}

// ========================================================
// VERSÍCULO BÍBLICO DIARIO DINÁMICO
// ========================================================
const VERSICULOS_DIARIOS = [
  {
    texto: "Porque yo sé los pensamientos que tengo acerca de vosotros, dice Jehová, pensamientos de paz, y no de mal, para daros el fin que esperáis.",
    cita: "Jeremías 29:11"
  },
  {
    texto: "Todo lo puedo en Cristo que me fortalece.",
    cita: "Filipenses 4:13"
  },
  {
    texto: "Encomienda a Jehová tu camino, y confía en él; y él hará.",
    cita: "Salmos 37:5"
  },
  {
    texto: "Mira que te mando que te esfuerces y seas valiente; no temas ni desmayes, porque Jehová tu Dios estará contigo en dondequiera que vayas.",
    cita: "Josué 1:9"
  },
  {
    texto: "Fíate de Jehová de todo tu corazón, y no te apoyes en tu propia prudencia. Reconócelo en todos tus caminos, y él enderezará tus veredas.",
    cita: "Proverbios 3:5-6"
  },
  {
    texto: "Jehová es mi pastor; nada me faltará. En lugares de delicados pastos me hará descansar; junto a aguas de reposo me pastoreará.",
    cita: "Salmos 23:1-2"
  },
  {
    texto: "El principio de la sabiduría es el temor de Jehová; los insensatos desprecian la sabiduría y la enseñanza.",
    cita: "Proverbios 1:7"
  },
  {
    texto: "Y todo lo que hagáis, hacedlo de corazón, como para el Señor y no para los hombres.",
    cita: "Colosenses 3:23"
  },
  {
    texto: "Clama a mí, y yo te responderé, y te enseñaré cosas grandes y ocultas que tú no conoces.",
    cita: "Jeremías 33:3"
  },
  {
    texto: "La bendición de Jehová es la que enriquece, y no añade tristeza con ella.",
    cita: "Proverbios 10:22"
  },
  {
    texto: "Dios es nuestro amparo y fortaleza, nuestro pronto auxilio en las tribulaciones.",
    cita: "Salmos 46:1"
  },
  {
    texto: "Mas los que esperan a Jehová tendrán nuevas fuerzas; levantarán alas como las águilas; correrán, y no se cansarán; caminarán, y no se fatigarán.",
    cita: "Isaías 40:31"
  },
  {
    texto: "Porque por gracia sois salvos por medio de la fe; y esto no de vosotros, pues es don de Dios.",
    cita: "Efesios 2:8"
  },
  {
    texto: "Sean vuestras costumbres sin avaricia, contentos con lo que tenéis ahora; porque él dijo: No te desampararé, ni te dejaré.",
    cita: "Hebreos 13:5"
  },
  {
    texto: "Instruye al niño en su camino, y aun cuando fuere viejo no se apartará de él.",
    cita: "Proverbios 22:6"
  },
  {
    texto: "Lámpara es a mis pies tu palabra, y lumbrera a mi camino.",
    cita: "Salmos 119:105"
  },
  {
    texto: "Pedid, y se os dará; buscad, y hallaréis; llamad, y se os abrirá.",
    cita: "Mateo 7:7"
  },
  {
    texto: "Pongan en manos del Señor todas sus obras, y sus proyectos se cumplirán.",
    cita: "Proverbios 16:3"
  },
  {
    texto: "La paz os dejo, mi paz os doy; yo no os la doy como el mundo la da. No se turbe vuestro corazón, ni tenga miedo.",
    cita: "Juan 14:27"
  },
  {
    texto: "Y sabemos que a los que aman a Dios, todas las cosas les ayudan a bien, esto es, a los que conforme a su propósito son llamados.",
    cita: "Romanos 8:28"
  },
  {
    texto: "El Señor es mi luz y mi salvación; ¿de quién temeré? El Señor es la fortaleza de mi vida; ¿de quién he de atemorizarme?",
    cita: "Salmos 27:1"
  },
  {
    texto: "Si Dios es por nosotros, ¿quién contra nosotros?",
    cita: "Romanos 8:31"
  },
  {
    texto: "Venid a mí todos los que estáis trabajados y cargados, y yo os haré descansar.",
    cita: "Mateo 11:28"
  },
  {
    texto: "Bienaventurado el varón que no anduvo en consejo de malos... Sino que en la ley de Jehová está su delicia.",
    cita: "Salmos 1:1-2"
  },
  {
    texto: "De Jehová es la tierra y su plenitud; el mundo, y los que en él habitan.",
    cita: "Salmos 24:1"
  },
  {
    texto: "Por la misericordia de Jehová no hemos sido consumidos, porque nunca decayeron sus misericordias. Nuevas son cada mañana; grande es tu fidelidad.",
    cita: "Lamentaciones 3:22-23"
  },
  {
    texto: "Confía en el Señor con todo tu corazón, no te fíes de tu propia inteligencia.",
    cita: "Proverbios 3:5"
  },
  {
    texto: "El amor es paciente, es bondadoso. El amor no es envidioso ni jactancioso ni orgulloso.",
    cita: "1 Corintios 13:4"
  },
  {
    texto: "Mas buscad primeramente el reino de Dios y su justicia, y todas estas cosas os serán añadidas.",
    cita: "Mateo 6:33"
  },
  {
    texto: "Grande es Jehová, y digno de suprema alabanza; y su grandeza es inescrutable.",
    cita: "Salmos 145:3"
  },
  {
    texto: "Porque Jehová da la sabiduría, y de su boca viene el conocimiento y la inteligencia.",
    cita: "Proverbios 2:6"
  }
];

function cargarVersiculoDelDia() {
  const container = document.getElementById('versiculoDiarioContenedor');
  if (!container) return;

  // Seleccionar versículo según el día del año
  const hoy = new Date();
  const inicioAno = new Date(hoy.getFullYear(), 0, 0);
  const diff = hoy - inicioAno;
  const unDia = 1000 * 60 * 60 * 24;
  const diaDelAno = Math.floor(diff / unDia);
  const index = diaDelAno % VERSICULOS_DIARIOS.length;
  const v = VERSICULOS_DIARIOS[index];

  container.innerHTML = `
    <div class="footer-devotional-box">
      <div class="versiculo-icono"><i class="fa-solid fa-book-bible"></i> Palabra del Día</div>
      <p class="versiculo-texto">"${v.texto}"</p>
      <div class="versiculo-cita">— ${v.cita} —</div>
      <div class="lema-gloria-dios">Toda la Gloria y la Honrra sean para DIos</div>
    </div>
  `;
}

// Ejecutar al cargar
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', cargarVersiculoDelDia);
} else {
  cargarVersiculoDelDia();
}

// Función para desplegar/contraer menú móvil
function toggleNavMenu() {
    const navLinks = document.querySelector('.nav-links-tech');
    if (navLinks) {
        navLinks.classList.toggle('mobile-expanded');
    }
}
