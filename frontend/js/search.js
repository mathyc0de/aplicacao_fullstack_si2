let lastFilters = {};

function hasActiveFilters(filters = lastFilters) {
  return ["nome", "similar", "cargo", "orgao", "uf", "situacao"].some(
    (key) => filters[key]
  );
}

function syncSortButtons() {
  const current = lastFilters.ordenar || "nome";
  const direction = lastFilters.ordem || (current === "remuneracao" ? "desc" : "asc");
  document.querySelectorAll(".sort-btn").forEach((btn) => {
    const header = btn.closest("th");
    if (btn.dataset.ordenar === current) {
      header.setAttribute("aria-sort", direction === "desc" ? "descending" : "ascending");
    } else {
      header.removeAttribute("aria-sort");
    }
  });
}

let searchInFlight = false;

async function runSearch(page = 1) {
  if (searchInFlight) {
    return;
  }
  searchInFlight = true;
  const submit = document.querySelector("#search-form button[type='submit']");
  if (submit) {
    submit.disabled = true;
  }
  showAlert("");
  setStatus("idle", "consultando");
  try {
    const payload = await searchServidores({ ...lastFilters, page });
    if (payload.total === 0) {
      renderEmpty("Nenhum registro encontrado para os filtros informados.");
      setStatus("err", "vazio");
      return;
    }
    ui.meta.textContent = payload.multiplo
      ? `${payload.total} registros encontrados, exibidos de forma paginada.`
      : "Um único registro encontrado.";
    if (payload.total === 1) {
      renderSingle(payload.items[0]);
    } else {
      renderTable(payload.items);
    }
    updatePagination(payload);
    syncSortButtons();
    setStatus("ok", "ok");
  } catch (error) {
    renderEmpty("Não foi possível concluir a consulta.");
    showAlert(typeof humanizeApiError === "function" ? humanizeApiError(error) : error.message);
    setStatus("err", error.payload?.error || "erro");
  } finally {
    searchInFlight = false;
    if (submit) {
      submit.disabled = false;
    }
  }
}

function bindSearchForm() {
  const form = document.getElementById("search-form");
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    try {
      lastFilters = {
        ...collectFilters(form),
        ordenar: lastFilters.ordenar,
        ordem: lastFilters.ordem,
      };
      runSearch(1);
    } catch (error) {
      showAlert(error.message);
      setStatus("err", "filtro");
    }
  });
  form.addEventListener("reset", () => {
    lastFilters = {};
    showAlert("");
    renderEmpty("Informe um filtro para iniciar a consulta.");
    document.querySelectorAll(".sort-btn").forEach((btn) => {
      btn.closest("th").removeAttribute("aria-sort");
    });
    setStatus("idle", "aguardando");
  });
  document.getElementById("prev-page").addEventListener("click", () => {
    if (Pagination.hasPrev) runSearch(Pagination.page - 1);
  });
  document.getElementById("next-page").addEventListener("click", () => {
    if (Pagination.hasNext) runSearch(Pagination.page + 1);
  });
}

function bindSortHeaders() {
  document.querySelectorAll(".sort-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!hasActiveFilters()) {
        showAlert("Informe um filtro para iniciar a consulta.");
        return;
      }
      const key = btn.dataset.ordenar;
      if (lastFilters.ordenar === key) {
        lastFilters.ordem = lastFilters.ordem === "desc" ? "asc" : "desc";
      } else {
        lastFilters.ordenar = key;
        lastFilters.ordem = key === "remuneracao" ? "desc" : "asc";
      }
      runSearch(1);
    });
  });
}
