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
    setStartupLoading(true, "Carregando...");
  }

  try {
    await hydrateCatalogs();
  } finally {
    if (typeof setStartupLoading === "function") {
      setStartupLoading(false);
    }
  }
});