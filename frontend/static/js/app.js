// app.js — controle geral

const API = window.location.origin;

// Tabs
document.querySelectorAll(".tab-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    const target = btn.dataset.tab;
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(target).classList.add("active");

    if (target === "tab-leads")     loadLeads();
    if (target === "tab-dashboard") loadDashboard();
  });
});

// Toast
function showToast(msg, type = "success") {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.className   = `show ${type}`;
  setTimeout(() => { t.className = ""; }, 3200);
}

// Status bar
function setStatus(msg) {
  document.getElementById("status-msg").textContent = msg;
}

function escapeHtml(value) {
  return String(value ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

// Badge de status
function statusBadge(status) {
  const map = {
    "Não Contatado": "nao-contatado",
    "Contatado":     "contatado",
    "Em Negociação": "negociacao",
    "Cliente":       "cliente",
    "Perdido":       "perdido",
  };
  const cls = map[status] || "nao-contatado";
  return `<span class="badge badge-${cls}">${escapeHtml(status)}</span>`;
}
