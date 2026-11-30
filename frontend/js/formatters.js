function formatSituacao(value) {
  return value === "APOSENTADO" ? "Aposentado" : "Ativo";
}

function formatMeta(total, page, lastPage) {
  if (total === 1) {
    return "Registro único encontrado.";
  }
  return `${total} registros · página ${page} de ${lastPage}`;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

const moedaFormatter = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });

function formatMoeda(value) {
  return value === null || value === undefined ? "" : moedaFormatter.format(value);
}

// "2017-01-31" -> "31/01/2017" (sem passar por Date, para não sofrer com fuso).
function formatData(iso) {
  if (!iso) return "";
  const [ano, mes, dia] = iso.split("-");
  return `${dia}/${mes}/${ano}`;
}

const MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];

// "2017-01-01" -> "jan/2017"
function formatMes(iso) {
  if (!iso) return "";
  const [ano, mes] = iso.split("-");
  return `${MESES[Number(mes) - 1]}/${ano}`;
}
