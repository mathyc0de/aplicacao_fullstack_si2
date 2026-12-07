let lastFilters = {};

function hasActiveFilters(filters = lastFilters) {
  return ["nome", "similar", "cargo", "orgao", "uf", "situacao", "salario"].some(
    (key) => filters[key]
  );
}

function syncSortButtons() {
  const current = lastFilters.ordenar || "nome";
  const direction = lastFilters.ordem || (current === "remuneracao" ? "desc" : "asc");
  const select = document.getElementById("ordenar-select");
  if (select) {
    const targetValue = `${current}|${direction}`;
    const hasOption = Array.from(select.options).some((opt) => opt.value === targetValue);
    if (hasOption) {
      select.value = targetValue;
    }
  }
  document.querySelectorAll(".sort-btn").forEach((btn) => {
    const header = btn.closest("th");
    if (btn.dataset.ordenar === current) {
      header.setAttribute("aria-sort", direction === "desc" ? "descending" : "ascending");
    } else {
      header.removeAttribute("aria-sort");
    }
  });
}

async function runSearch(page = 1) {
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
  }
}

function bindSearchForm() {
  const form = document.getElementById("search-form");
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    try {
      const collected = collectFilters(form);
      const [ordenar, ordem] = (collected.ordenar || "nome|asc").split("|");
      delete collected.ordenar;
      lastFilters = {
        ...collected,
        ordenar,
        ordem,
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
    const select = document.getElementById("ordenar-select");
    if (select) select.value = "nome|asc";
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
      syncSortButtons();
      runSearch(1);
    });
  });
}
