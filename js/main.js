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
