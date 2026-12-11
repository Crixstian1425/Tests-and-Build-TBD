// Lógica frontend que consulta ConfigCat/Feature Flags y actualiza operaciones e historial

function toggleElemento(id, activo) {
  const el = document.getElementById(id);
  if (!el) return;
  el.classList.toggle("hidden", !activo);
}

async function cargarFlags() {
  const userId = document.getElementById("userId").value || "anonymous";
  const resp = await fetch(`/api/flags?user_id=${encodeURIComponent(userId)}`);
  const data = await resp.json();
  const flags = data.flags || {};

  toggleElemento("btnResta", Boolean(flags.resta_enabled));
  toggleElemento("btnMultiplicar", Boolean(flags.multiplicacion_enabled));
  toggleElemento("btnDividir", Boolean(flags.division_enabled));
  toggleElemento("historialBox", Boolean(flags.historial_enabled));

  document.getElementById("flagsEstado").textContent =
    `Flags (${data.user_id}): ${JSON.stringify(flags)}`;

  if (flags.historial_enabled) {
    await cargarHistorial();
  }
}

async function cargarHistorial() {
  const userId = document.getElementById("userId").value || "anonymous";
  const resp = await fetch(`/api/historial?user_id=${encodeURIComponent(userId)}`);
  if (!resp.ok) return;
  const data = await resp.json();
  const lista = document.getElementById("historialLista");
  lista.innerHTML = "";
  for (const item of (data.historial || []).slice(-5).reverse()) {
    const li = document.createElement("li");
    li.textContent = `${item.operacion}(${item.a}, ${item.b}) = ${item.resultado}`;
    lista.appendChild(li);
  }
}

async function calcular(operacion) {
  const a = document.getElementById("numA").value;
  const b = document.getElementById("numB").value;
  const userId = document.getElementById("userId").value || "anonymous";

  const url = `/api/${operacion}?a=${encodeURIComponent(a)}&b=${encodeURIComponent(b)}&user_id=${encodeURIComponent(userId)}`;
  const resp = await fetch(url);
  const data = await resp.json();

  const out = document.getElementById("resultado");
  if (!resp.ok) {
    out.textContent = `Bloqueado (${resp.status}): ${data.error}`;
    return;
  }
  out.textContent = `Resultado (${data.operacion}): ${data.resultado}`;
  await cargarHistorial();
}

document.getElementById("refreshFlags").addEventListener("click", cargarFlags);
window.addEventListener("DOMContentLoaded", cargarFlags);
