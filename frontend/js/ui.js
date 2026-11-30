const ui = {
  meta: document.getElementById("results-meta"),
  chip: document.getElementById("status-chip"),
  alert: document.getElementById("alert"),
  table: document.getElementById("results-table"),
  tbody: document.querySelector("#results-table tbody"),
  card: document.getElementById("single-card"),
  pagination: document.getElementById("pagination"),
};

function setStatus(kind, label) {
  ui.chip.className = `chip ${kind}`;
  ui.chip.textContent = label;
}

function showAlert(message) {
  ui.alert.hidden = !message;
  ui.alert.textContent = message || "";
}

function renderEmpty(message) {
  ui.table.hidden = true;
  ui.card.hidden = true;
  ui.pagination.hidden = true;
  ui.meta.textContent = message;
}

function renderSingle(item) {
  ui.table.hidden = true;
  ui.card.hidden = false;
  ui.card.innerHTML = `
    <h3>${escapeHtml(item.nome)}</h3>
    <dl>
      <dt>Cargo</dt><dd>${escapeHtml(item.cargo.descricao)}</dd>
      <dt>Órgão</dt><dd>${escapeHtml(item.orgao.sigla)} · ${escapeHtml(item.orgao.nome)}</dd>
      <dt>UF</dt><dd>${escapeHtml(item.uf || "—")}</dd>
      <dt>Situação</dt><dd>${escapeHtml(item.situacao)}</dd>
      <dt>CPF</dt><dd>${escapeHtml(item.cpf_mascarado || "—")}</dd>
      <dt>Matrícula</dt><dd>${escapeHtml(item.matricula || "—")}</dd>
      <dt>Remuneração</dt><dd>${escapeHtml(formatMoeda(item.remuneracao) || "—")}${
        item.mes_referencia ? ` (ref. ${escapeHtml(formatMes(item.mes_referencia))})` : ""
      }</dd>
      <dt>Aposentadoria</dt><dd>${escapeHtml(item.tipo_aposentadoria || "—")} ${escapeHtml(formatData(item.data_aposentadoria))}</dd>
    </dl>
  `;
}

function renderTable(items) {
  ui.card.hidden = true;
  ui.table.hidden = false;
  ui.tbody.innerHTML = items
    .map(
      (item) => `
        <tr>
          <td>${escapeHtml(item.nome)}</td>
          <td>${escapeHtml(item.cargo.descricao)}</td>
          <td>${escapeHtml(item.orgao.sigla || item.orgao.nome)}</td>
          <td>${escapeHtml(item.uf || "—")}</td>
          <td>${escapeHtml(item.situacao)}</td>
          <td class="num">${escapeHtml(formatMoeda(item.remuneracao) || "—")}</td>
        </tr>`
    )
    .join("");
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
