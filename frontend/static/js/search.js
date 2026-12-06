// search.js — aba de busca

async function initSearch() {
  try {
    const resp = await fetch(`${API}/api/search/types`);
    const data = await resp.json();
    const sel  = document.getElementById("s-type");
    sel.innerHTML = '<option value="">Selecione o nicho...</option>';
    data.types.forEach(t => {
      const opt = document.createElement("option");
      opt.value = t; opt.textContent = t;
      sel.appendChild(opt);
    });
  } catch (e) {
    console.error("Erro ao carregar tipos:", e);
    showToast("Erro ao conectar com o servidor.", "error");
  }
}

async function doSearch() {
  const type   = document.getElementById("s-type").value;
  const city   = document.getElementById("s-city").value.trim();
  const neigh  = document.getElementById("s-neighborhood").value.trim();
  const radius = parseFloat(document.getElementById("s-radius").value) || 5;
  const maxr   = parseInt(document.getElementById("s-max").value) || 50;

  if (!type || !city) {
    showAlert("search-alert", "Preencha Tipo de Negócio e Cidade.", "danger");
    return;
  }

  const btn = document.getElementById("search-btn");
  btn.disabled    = true;
  btn.textContent = "🔄  Buscando...";
  setProgress(10, "Conectando com OpenStreetMap...");
  hideAlert("search-alert");

  let pct = 10;
  const ticker = setInterval(() => {
    pct = Math.min(pct + 4, 85);
    setProgress(pct, "Buscando empresas na região...");
  }, 600);

  try {
    const resp = await fetch(`${API}/api/search`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        business_type: type,
        city,
        neighborhood: neigh,
        radius_km:    radius,
        max_results:  maxr,
      }),
    });

    clearInterval(ticker);

    const text = await resp.text();
    if (!text) throw new Error("Servidor retornou resposta vazia. Verifique o CMD.");

    const result = JSON.parse(text);
    if (!resp.ok) throw new Error(result.detail || `Erro ${resp.status}`);

    setProgress(100, "Concluído!");
    showAlert(
      "search-alert",
      `✅ Busca concluída!  Encontrados: ${result.total_found}  |  ` +
      `Salvos: ${result.saved}  |  Duplicatas: ${result.duplicates}`,
      "success"
    );
    setStatus(`Última busca: ${result.total_found} encontrados · ${result.saved} salvos`);
    showToast(`${result.saved} novos leads adicionados!`);

    // Vai automaticamente para o painel de leads
    document.querySelector('[data-tab="tab-leads"]').click();

  } catch (e) {
    clearInterval(ticker);
    setProgress(0, "Erro na busca.");
    showAlert("search-alert", `❌ ${e.message}`, "danger");
    showToast(e.message, "error");
  } finally {
    btn.disabled    = false;
    btn.textContent = "🔍  Buscar Leads";
  }
}

function setProgress(pct, msg) {
  document.getElementById("progress-bar").style.width = pct + "%";
  document.getElementById("progress-label").textContent = msg;
}

function showAlert(id, msg, type) {
  const el = document.getElementById(id);
  el.textContent = msg;
  el.className   = `alert alert-${type} show`;
}

function hideAlert(id) {
  document.getElementById(id).className = "alert";
}

// Inicia ao carregar
initSearch();
