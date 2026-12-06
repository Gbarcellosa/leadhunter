// leads.js — aba CRM

let allLeads     = [];
let selectedLead = null;

const STATUS_OPTIONS = [
  "Não Contatado", "Contatado",
  "Em Negociação", "Cliente", "Perdido"
];

// ── Carregamento ──────────────────────────────────────────────────────────
async function loadLeads() {
  const cat    = document.getElementById("f-category").value;
  const status = document.getElementById("f-status").value;
  const city   = document.getElementById("f-city").value.trim();

  const params = new URLSearchParams();
  if (cat)    params.set("category", cat);
  if (status) params.set("status",   status);
  if (city)   params.set("city",     city);

  try {
    const resp = await fetch(`${API}/api/leads?${params}`);
    const text = await resp.text();
    const data = JSON.parse(text);
    allLeads   = data.leads || [];
    renderTable(allLeads);
    document.getElementById("leads-count").textContent = `${data.total} lead(s)`;
    await loadFilterOptions();
  } catch (e) {
    console.error("Erro ao carregar leads:", e);
    showToast("Erro ao carregar leads.", "error");
  }
}

async function loadFilterOptions() {
  try {
    const [catResp, cityResp] = await Promise.all([
      fetch(`${API}/api/leads/categories`),
      fetch(`${API}/api/leads/cities`),
    ]);
    const { categories } = await catResp.json();

    const catSel  = document.getElementById("f-category");
    const prevCat = catSel.value;
    catSel.innerHTML = '<option value="">Todas Categorias</option>';
    categories.forEach(c => {
      const o = document.createElement("option");
      o.value = c; o.textContent = c;
      if (c === prevCat) o.selected = true;
      catSel.appendChild(o);
    });
  } catch (e) {
    console.error("Erro ao carregar filtros:", e);
  }
}

// ── Tabela ────────────────────────────────────────────────────────────────
function renderTable(leads) {
  const tbody = document.getElementById("leads-tbody");
  tbody.innerHTML = "";

  if (!leads || !leads.length) {
    tbody.innerHTML = `<tr><td colspan="7"
      style="text-align:center;color:#888;padding:32px">
      Nenhum lead encontrado. Faça uma busca para começar.
    </td></tr>`;
    return;
  }

  leads.forEach(lead => {
    const tr = document.createElement("tr");
    if (selectedLead?.id === lead.id) tr.classList.add("selected");

    tr.innerHTML = `
      <td><strong>${escapeHtml(lead.name)}</strong></td>
      <td>${escapeHtml(lead.category)}</td>
      <td>${escapeHtml(lead.city)}</td>
      <td>${escapeHtml(lead.neighborhood || "—")}</td>
      <td>${statusBadge(lead.status)}</td>
      <td>${escapeHtml(lead.phone || "—")}</td>
      <td>${lead.created_at?.slice(0,10) || "—"}</td>
    `;

    tr.addEventListener("click", () => selectLead(lead));
    tbody.appendChild(tr);
  });
}

// ── Seleção ───────────────────────────────────────────────────────────────
function selectLead(lead) {
  selectedLead = lead;
  renderTable(allLeads);

  document.getElementById("d-name").textContent = lead.name;
  document.getElementById("d-meta").textContent = `${lead.category}  •  ${lead.city}`;
  document.getElementById("d-addr").textContent = lead.address || "Endereço não disponível";

  document.getElementById("d-phone").value        = lead.phone || "";
  document.getElementById("d-observations").value = lead.observations || "";

  const sel = document.getElementById("d-status");
  sel.innerHTML = "";
  STATUS_OPTIONS.forEach(s => {
    const o = document.createElement("option");
    o.value = s; o.textContent = s;
    if (s === lead.status) o.selected = true;
    sel.appendChild(o);
  });

  document.getElementById("d-maps-btn").style.display =
    (lead.latitude && lead.longitude) ? "flex" : "none";
  document.getElementById("d-site-btn").style.display =
    lead.website ? "flex" : "none";

  document.getElementById("d-save-btn").disabled   = false;
  document.getElementById("d-delete-btn").disabled = false;
}

// ── Salvar ────────────────────────────────────────────────────────────────
async function saveLead() {
  if (!selectedLead) return;

  const body = {
    status:       document.getElementById("d-status").value,
    observations: document.getElementById("d-observations").value,
    phone:        document.getElementById("d-phone").value,
  };

  try {
    const resp = await fetch(`${API}/api/leads/${selectedLead.id}`, {
      method:  "PATCH",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify(body),
    });

    if (resp.ok) {
      showToast("Lead salvo com sucesso!");
      Object.assign(selectedLead, body);
      await loadLeads();
    } else {
      showToast("Erro ao salvar.", "error");
    }
  } catch (e) {
    showToast("Erro ao salvar.", "error");
  }
}

// ── Excluir ───────────────────────────────────────────────────────────────
async function deleteLead() {
  if (!selectedLead) return;
  if (!confirm(`Excluir permanentemente "${selectedLead.name}"?`)) return;

  try {
    const resp = await fetch(`${API}/api/leads/${selectedLead.id}`, { method: "DELETE" });
    if (resp.ok) {
      showToast("Lead excluído.");
      selectedLead = null;
      resetPanel();
      await loadLeads();
    } else {
      showToast("Erro ao excluir.", "error");
    }
  } catch (e) {
    showToast("Erro ao excluir.", "error");
  }
}

function resetPanel() {
  document.getElementById("d-name").textContent   = "← Selecione um lead";
  document.getElementById("d-meta").textContent   = "";
  document.getElementById("d-addr").textContent   = "";
  document.getElementById("d-phone").value         = "";
  document.getElementById("d-observations").value  = "";
  document.getElementById("d-save-btn").disabled   = true;
  document.getElementById("d-delete-btn").disabled = true;
  document.getElementById("d-maps-btn").style.display = "none";
  document.getElementById("d-site-btn").style.display = "none";
}

// ── Ações externas ────────────────────────────────────────────────────────
function openMaps() {
  if (selectedLead?.latitude && selectedLead?.longitude)
    window.open(`https://www.google.com/maps?q=${selectedLead.latitude},${selectedLead.longitude}`, "_blank");
}

function openWebsite() {
  if (selectedLead?.website) {
    let url = selectedLead.website;
    if (!url.startsWith("http")) url = "https://" + url;
    window.open(url, "_blank");
  }
}

// ── Exportar Excel ────────────────────────────────────────────────────────
function exportExcel() {
  const cat    = document.getElementById("f-category").value;
  const status = document.getElementById("f-status").value;
  const city   = document.getElementById("f-city").value.trim();

  const params = new URLSearchParams();
  if (cat)    params.set("category", cat);
  if (status) params.set("status",   status);
  if (city)   params.set("city",     city);

  window.location.href = `${API}/api/export?${params}`;
  showToast("Gerando Excel...");
}

// ── Filtros ───────────────────────────────────────────────────────────────
document.getElementById("f-category").addEventListener("change", loadLeads);
document.getElementById("f-status").addEventListener("change",   loadLeads);
document.getElementById("f-city").addEventListener("input", () => {
  clearTimeout(window._cityTimer);
  window._cityTimer = setTimeout(loadLeads, 400);
});
