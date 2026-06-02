
const API_BASE = window.location.origin;

// ── Elementos del DOM ──────────────────────────────────────────────────
const formBuscar = document.getElementById("form-buscar");
const formAgregar = document.getElementById("form-agregar");
const inputOrigen = document.getElementById("input-origen");
const inputDestino = document.getElementById("input-destino");
const btnLimpiar = document.getElementById("btn-limpiar");
const btnBuscar = document.getElementById("btn-buscar");
const btnAgregar = document.getElementById("btn-agregar");
const loading = document.getElementById("loading");
const resultados = document.getElementById("resultados");
const errorContainer = document.getElementById("error-container");
const errorMsg = document.getElementById("error-msg");
const badgeDistancia = document.getElementById("badge-distancia");
const badgeTotal = document.getElementById("badge-total");
const rutaVisual = document.getElementById("ruta-visual");
const tablaRutas = document.getElementById("tabla-rutas");
const toastContainer = document.getElementById("toast-container");


function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1).replace(/_/g, " ");
}

//muestra las notificaciones
function showToast(message, type = "success") {
    const colors = {
        success: "bg-emerald-600/90 border-emerald-500/50",
        error: "bg-red-600/90 border-red-500/50",
        info: "bg-blue-600/90 border-blue-500/50",
    };
    const icons = {
        success: '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"/></svg>',
        error: '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>',
        info: '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>',
    };
    const toast = document.createElement("div");
    toast.className = `toast flex items-center gap-3 px-5 py-3 rounded-xl border text-white text-sm font-medium shadow-2xl ${colors[type]}`;
    toast.innerHTML = `${icons[type]}<span>${message}</span>`;
    toastContainer.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}


//controla el estado de carga
function setLoading(state) {
    loading.classList.toggle("hidden", !state);
    btnBuscar.disabled = state;
    btnBuscar.classList.toggle("opacity-50", state);
}


function hideResults() {
    resultados.classList.add("hidden");
    errorContainer.classList.add("hidden");
}


function showError(msg) {
    errorMsg.textContent = msg;
    errorContainer.classList.remove("hidden");
    resultados.classList.add("hidden");
}

//renderiza la ruta visual
function renderRutaVisual(ruta) {
    rutaVisual.innerHTML = "";
    ruta.forEach((ciudad, i) => {
        // Nodo de ciudad
        const node = document.createElement("span");
        node.className = "route-node inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-brand-500/15 border border-brand-500/30 text-brand-300 text-sm font-semibold";
        node.innerHTML = `
            <svg class="w-3.5 h-3.5 text-brand-400" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"/>
            </svg>
            ${capitalize(ciudad)}
        `;
        rutaVisual.appendChild(node);

        // Flecha entre ciudades
        if (i < ruta.length - 1) {
            const arrow = document.createElement("span");
            arrow.className = "text-slate-500 mx-1";
            arrow.innerHTML = `
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/>
                </svg>
            `;
            rutaVisual.appendChild(arrow);
        }
    });
}

//renderiza la tabla de todas las rutas
function renderTablaRutas(rutas) {
    tablaRutas.innerHTML = "";
    rutas.forEach((item, i) => {
        const tr = document.createElement("tr");
        tr.className = `table-row-hover border-b border-slate-700/30 ${i === 0 ? "bg-brand-500/5" : ""}`;
        const rutaTexto = item.ruta.map(c => capitalize(c)).join(" → ");
        tr.innerHTML = `
            <td class="px-4 py-3.5 text-sm font-semibold ${i === 0 ? "text-brand-400" : "text-slate-500"}">${i + 1}</td>
            <td class="px-4 py-3.5 text-sm ${i === 0 ? "text-white font-semibold" : "text-slate-300"}">${rutaTexto}</td>
            <td class="px-4 py-3.5 text-sm text-right font-mono font-semibold ${i === 0 ? "text-brand-400" : "text-slate-400"}">${item.distancia} km</td>
        `;
        tablaRutas.appendChild(tr);
    });
}

// Evento buscar rutas
formBuscar.addEventListener("submit", async (e) => {
    e.preventDefault();
    const origen = inputOrigen.value.trim().toLowerCase();
    const destino = inputDestino.value.trim().toLowerCase();

    if (!origen || !destino) return;

    hideResults();
    setLoading(true);

    try {
        const res = await fetch(`${API_BASE}/buscar_rutas`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ origen, destino }),
        });

        const data = await res.json();

        if (!res.ok) {
            showError(data.error || "Error desconocido al buscar rutas.");
            return;
        }

        // Ruta mas corta
        const corta = data.ruta_mas_corta;
        badgeDistancia.textContent = `⚡ ${corta.distancia} km`;
        renderRutaVisual(corta.ruta);

        // Todas las rutas
        const todas = data.todas_las_rutas;
        badgeTotal.textContent = `${todas.length} ruta${todas.length !== 1 ? "s" : ""}`;
        renderTablaRutas(todas);

        resultados.classList.remove("hidden");
        errorContainer.classList.add("hidden");

    } catch (err) {
        showError("No se pudo conectar con el servidor. ¿Está corriendo Flask en " + API_BASE + "?");
    } finally {
        setLoading(false);
    }
});

// Evento limpiar
btnLimpiar.addEventListener("click", () => {
    inputOrigen.value = "";
    inputDestino.value = "";
    hideResults();
    inputOrigen.focus();
});

// Evento agregar conexion
formAgregar.addEventListener("submit", async (e) => {
    e.preventDefault();
    const origen = document.getElementById("add-origen").value.trim().toLowerCase();
    const destino = document.getElementById("add-destino").value.trim().toLowerCase();
    const distancia = document.getElementById("add-distancia").value.trim();

    if (!origen || !destino || !distancia) return;

    btnAgregar.disabled = true;
    btnAgregar.classList.add("opacity-50");

    try {
        const res = await fetch(`${API_BASE}/agregar_conexion`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ origen, destino, distancia: parseInt(distancia) }),
        });

        const data = await res.json();

        if (!res.ok) {
            showToast(data.error || "Error al agregar conexión.", "error");
            return;
        }

        showToast(`${capitalize(origen)} ↔ ${capitalize(destino)} (${distancia} km) agregada`, "success");
        formAgregar.reset();

    } catch (err) {
        showToast("No se pudo conectar con el servidor.", "error");
    } finally {
        btnAgregar.disabled = false;
        btnAgregar.classList.remove("opacity-50");
    }
});
