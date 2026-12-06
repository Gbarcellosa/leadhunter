// dashboard.js — gráficos e KPIs

let chartPie  = null;
let chartBar  = null;
let chartLine = null;

const STATUS_COLORS = {
  "Não Contatado": "#B0B0B0",
  "Contatado":     "#28A745",
  "Em Negociação": "#FFC107",
  "Cliente":       "#007BFF",
  "Perdido":       "#DC3545",
};

async function loadDashboard() {
  try {
    const resp  = await fetch(`${API}/api/dashboard/stats`);
    const stats = await resp.json();

    document.getElementById("kpi-total").textContent         = stats.total ?? 0;
    document.getElementById("kpi-contatado").textContent     = stats.by_status?.["Contatado"]     ?? 0;
    document.getElementById("kpi-negociacao").textContent    = stats.by_status?.["Em Negociação"] ?? 0;
    document.getElementById("kpi-cliente").textContent       = stats.by_status?.["Cliente"]       ?? 0;
    document.getElementById("kpi-nao-contatado").textContent = stats.by_status?.["Não Contatado"] ?? 0;
    document.getElementById("kpi-perdido").textContent       = stats.by_status?.["Perdido"]       ?? 0;

    drawPie(stats.by_status   || {});
    drawBar(stats.by_category || {});
    drawLine(stats.by_day     || []);
  } catch (e) {
    console.error("Erro ao carregar dashboard:", e);
    showToast("Erro ao carregar dashboard.", "error");
  }
}

function drawPie(by_status) {
  const ctx    = document.getElementById("chart-pie").getContext("2d");
  const labels = Object.keys(by_status);
  const data   = Object.values(by_status);
  const colors = labels.map(l => STATUS_COLORS[l] || "#AAAAAA");

  if (chartPie) chartPie.destroy();
  chartPie = new Chart(ctx, {
    type: "doughnut",
    data: { labels, datasets: [{ data, backgroundColor: colors, borderWidth: 2 }] },
    options: {
      responsive: true,
      plugins: { legend: { position: "bottom", labels: { font: { size: 11 } } } },
    },
  });
}

function drawBar(by_category) {
  const ctx     = document.getElementById("chart-bar").getContext("2d");
  const entries = Object.entries(by_category).slice(0, 8);
  const labels  = entries.map(([k]) => k);
  const data    = entries.map(([,v]) => v);

  if (chartBar) chartBar.destroy();
  chartBar = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{ label: "Leads", data, backgroundColor: "#2E86AB", borderRadius: 4 }],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { beginAtZero: true, ticks: { font: { size: 11 } } },
        y: { ticks: { font: { size: 11 } } },
      },
    },
  });
}

function drawLine(by_day) {
  const ctx    = document.getElementById("chart-line").getContext("2d");
  const labels = by_day.map(d => d.day?.slice(5));
  const data   = by_day.map(d => d.count);

  if (chartLine) chartLine.destroy();
  chartLine = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [{
        label: "Cadastros",
        data,
        borderColor:     "#1E3A5F",
        backgroundColor: "rgba(46,134,171,.12)",
        borderWidth: 2,
        pointRadius: 4,
        fill: true,
        tension: 0.3,
      }],
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { font: { size: 10 }, maxTicksLimit: 8 } },
        y: { beginAtZero: true, ticks: { font: { size: 11 } } },
      },
    },
  });
}
