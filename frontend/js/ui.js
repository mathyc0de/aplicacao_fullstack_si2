const ui = {
  meta: document.getElementById("results-meta"),
  chip: document.getElementById("status-chip"),
  alert: document.getElementById("alert"),
  table: document.getElementById("results-table"),
  tbody: document.querySelector("#results-table tbody"),
  card: document.getElementById("single-card"),
  pagination: document.getElementById("pagination"),
  hint: document.getElementById("results-hint"),
  startupLoading: document.getElementById("startup-loading"),
  startupLoadingText: document.getElementById("startup-loading-text"),
};

function setStartupLoading(visible, message) {
  if (!ui.startupLoading) return;
  if (message && ui.startupLoadingText) {
    ui.startupLoadingText.textContent = message;
  }
  ui.startupLoading.hidden = !visible;
}

function updateStartupLoadingMessage(message) {
  if (ui.startupLoadingText && message) {
    ui.startupLoadingText.textContent = message;
  }
}

let currentItems = [];

function setStatus(kind, label) {
  ui.chip.className = `chip ${kind}`;
  ui.chip.textContent = label;
}

function showAlert(message) {
  ui.alert.hidden = !message;
  ui.alert.textContent = message || "";
}

function renderEmpty(message) {
  currentItems = [];
  ui.table.hidden = true;
  ui.hint.hidden = true;
  ui.card.hidden = true;
  ui.pagination.hidden = true;
  ui.meta.textContent = message;
}

function labelRemuneracao(item) {
  return item.situacao === "APOSENTADO" ? "Provento bruto" : "Remuneração bruta";
}

// Cada grupo lista [rótulo, valor já formatado]; campos vazios não aparecem.
function detailGroups(item) {
  const orgao = [item.orgao.sigla, item.orgao.nome].filter(Boolean).join(" · ");
  const remuneracao =
    item.remuneracao === null || item.remuneracao === undefined
      ? ""
      : `${formatMoeda(item.remuneracao)}${
          item.mes_referencia ? ` (ref. ${formatMes(item.mes_referencia)})` : ""
        }`;
  const groups = [
    {
      titulo: "Identificação",
      campos: [
        ["CPF", item.cpf_mascarado],
        ["Matrícula", item.matricula],
        ["Situação", formatSituacao(item.situacao)],
      ],
    },
    {
      titulo: "Vínculo",
      campos: [
        ["Cargo", item.cargo.descricao],
        ["Nomeação", item.nome_ocorrencia],
        ["Data de ingresso no serviço público", formatData(item.data_ingresso)],
        ["Classe", item.classe],
        ["Padrão", item.padrao],
        ["Nível", item.nivel],
        ["Órgão", orgao],
        ["UF de exercício", item.uf],
        ["UF da sede do órgão", item.orgao.uf_sede],
      ],
    },
    {
      titulo: "Remuneração",
      campos: [[labelRemuneracao(item), remuneracao]],
    },
  ];
  if (item.situacao === "APOSENTADO") {
    groups.push({
      titulo: "Aposentadoria",
      campos: [
        ["Tipo", item.tipo_aposentadoria],
        ["Data", formatData(item.data_aposentadoria)],
        ["Fundamento legal", item.fundamento_legal],
        ["Portaria", item.portaria],
      ],
    });
  }
  return groups
    .map((group) => ({ ...group, campos: group.campos.filter(([, valor]) => valor) }))
    .filter((group) => group.campos.length > 0);
}

function renderDetail(item, { closable }) {
  const sections = detailGroups(item)
    .map(
      (group) => `
        <section class="detail-group">
          <h4>${escapeHtml(group.titulo)}</h4>
          <dl class="detail-list">
            ${group.campos
              .map(
                ([rotulo, valor]) =>
                  `<div class="detail-item"><dt>${escapeHtml(rotulo)}</dt><dd>${escapeHtml(valor)}</dd></div>`
              )
              .join("")}
          </dl>
        </section>`
    )
    .join("");
  ui.card.innerHTML = `
    <header class="detail-head">
      <h3>${escapeHtml(item.nome)}</h3>
      ${closable ? '<button type="button" class="btn ghost detail-close">Fechar</button>' : ""}
    </header>
    <div class="detail-grid">${sections}</div>
  `;
  ui.card.hidden = false;
  if (closable) {
    ui.card.querySelector(".detail-close").addEventListener("click", closeDetail);
  }
}

function renderSingle(item) {
  currentItems = [item];
  ui.table.hidden = true;
  ui.hint.hidden = true;
  renderDetail(item, { closable: false });
}

function selectRow(index) {
  const item = currentItems[index];
  if (!item) return;
  ui.tbody.querySelectorAll("tr").forEach((row) => {
    row.classList.toggle("selected", Number(row.dataset.index) === index);
    row.setAttribute("aria-selected", String(Number(row.dataset.index) === index));
  });
  renderDetail(item, { closable: true });
  ui.card.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function closeDetail() {
  ui.card.hidden = true;
  ui.tbody.querySelectorAll("tr.selected").forEach((row) => {
    row.classList.remove("selected");
    row.setAttribute("aria-selected", "false");
  });
}

function renderTable(items) {
  currentItems = items;
  ui.card.hidden = true;
  ui.table.hidden = false;
  ui.hint.hidden = false;
  ui.tbody.innerHTML = items
    .map(
      (item, index) => `
        <tr data-index="${index}" tabindex="0" aria-selected="false"
            title="Ver todos os dados de ${escapeHtml(item.nome)}">
          <td>${escapeHtml(item.nome)}</td>
          <td>${escapeHtml(item.cargo.descricao)}</td>
          <td>${escapeHtml(item.orgao.sigla || item.orgao.nome)}</td>
          <td>${escapeHtml(item.uf || "—")}</td>
          <td>${escapeHtml(formatSituacao(item.situacao))}</td>
          <td class="num">${escapeHtml(formatMoeda(item.remuneracao) || "—")}</td>
        </tr>`
    )
    .join("");
}

function bindResultsTable() {
  const pick = (event) => {
    const row = event.target.closest("tr[data-index]");
    if (row) selectRow(Number(row.dataset.index));
  };
  ui.tbody.addEventListener("click", pick);
  ui.tbody.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      pick(event);
    }
  });
}

function fillSelect(select, values, getValue, getLabel) {
  values.forEach((item) => {
    const option = document.createElement("option");
    option.value = getValue(item);
    option.textContent = getLabel(item);
    select.appendChild(option);
  });
}

function fillDatalist(list, values) {
  list.innerHTML = values.map((value) => `<option value="${escapeHtml(value)}"></option>`).join("");
}
