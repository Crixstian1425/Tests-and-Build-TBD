// Lógica frontend que consulta los Feature Flags antes de exponer operaciones

async function cargarFlags() {
  const userId = document.getElementById("userId").value || "anonymous";
  const resp = await fetch(`/api/flags?user_id=${encodeURIComponent(userId)}`);
  const data = await resp.json();

  // Mostrar/ocultar el botón de resta según el estado de `resta_enabled`
  const btnResta = document.getElementById("btnResta");
  if (data.flags && data.flags.resta_enabled) {
    btnResta.classList.remove("hidden");
  } else {
    btnResta.classList.add("hidden");
  }

  document.getElementById("flagsEstado").textContent =
    `Flags (${data.user_id}): ${JSON.stringify(data.flags)}`;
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
}

document.getElementById("refreshFlags").addEventListener("click", cargarFlags);
window.addEventListener("DOMContentLoaded", cargarFlags);
