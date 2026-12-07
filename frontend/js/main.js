function ufsDoCatalogo(payload) {
  const todas = payload?.todas;
  if (Array.isArray(todas) && todas.length) {
    return todas;
  }
  const items = payload?.items;
  if (Array.isArray(items) && items.length) {
    return items.map((item) => String(item.uf || item).trim()).filter(Boolean);
  }
  return AppConfig.ufs;
}

async function waitForBackend({ maxAttempts = 30, intervalMs = 2000 } = {}) {
  for (let attempt = 1; attempt <= maxAttempts; attempt += 1) {
    try {
      const health = await fetchHealth();
      if (health?.ok) {
        return true;
      }
    } catch (_) {
      // Backend ainda inicializando ou em cold start
    }
    if (typeof updateStartupLoadingMessage === "function") {
      updateStartupLoadingMessage(
        attempt > 3
          ? `Aguardando o servidor iniciar (tentativa ${attempt})...`
          : "Inicializando servidor e conectando ao banco..."
      );
    }
    await new Promise((resolve) => setTimeout(resolve, intervalMs));
  }
  return false;
}

async function hydrateCatalogs() {
  const [ufs, cargos, orgaos] = await Promise.all([
    fetchUfs().catch(() => ({})),
    fetchCargos().catch(() => ({ items: [] })),
    fetchOrgaos().catch(() => ({ items: [] })),
  ]);
  fillSelect(
    document.getElementById("uf"),
    ufsDoCatalogo(ufs),
    (uf) => uf,
    (uf) => uf
  );
  fillDatalist(
    document.getElementById("cargos-list"),
    (cargos.items || []).map((item) => item.descricao)
  );
  fillDatalist(
    document.getElementById("orgaos-list"),
    (orgaos.items || []).flatMap((item) => [item.sigla, item.nome].filter(Boolean))
  );
}

document.addEventListener("DOMContentLoaded", async () => {
  bindSearchForm();
  bindResultsTable();
  if (typeof bindSortHeaders === "function") {
    bindSortHeaders();
  }

  if (typeof setStartupLoading === "function") {
    setStartupLoading(true, "Inicializando servidor e conectando ao banco...");
  }

  const ready = await waitForBackend();
  if (ready) {
    await hydrateCatalogs();
  } else if (typeof showAlert === "function") {
    showAlert("O servidor demorou para responder. Tente atualizar a página em instantes.");
  }

  if (typeof setStartupLoading === "function") {
    setStartupLoading(false);
  }
});