async function hydrateCatalogs() {
  const [cargos, orgaos] = await Promise.all([
    fetchCargos().catch(() => ({ items: [] })),
    fetchOrgaos().catch(() => ({ items: [] })),
  ]);
  fillDatalist(
    document.getElementById("cargos-list"),
    (cargos.items || []).map((item) => item.descricao)
  );
  fillDatalist(
    document.getElementById("orgaos-list"),
    (orgaos.items || []).flatMap((item) => [item.sigla, item.nome].filter(Boolean))
  );
}

document.addEventListener("DOMContentLoaded", () => {
  fillSelect(
    document.getElementById("uf"),
    AppConfig.ufs,
    (uf) => uf,
    (uf) => uf
  );
  bindSearchForm();
  bindResultsTable();
  if (typeof bindSortHeaders === "function") {
    bindSortHeaders();
  }
  hydrateCatalogs();
});
