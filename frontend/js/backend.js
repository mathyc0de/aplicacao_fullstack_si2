// No Render (plano Free) o Static Site responde na hora, mas o Web Service do
// backend hiberna e leva até ~1 min para subir (e o Neon também acorda sob
// demanda). Enquanto o /health não responder "status": "ok", as consultas
// ficam bloqueadas.
const Backend = {
  ready: false,
  pollIntervalMs: 3000,
  requestTimeoutMs: 60000,
};

async function checkBackendHealth() {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), Backend.requestTimeoutMs);
  try {
    const response = await fetch(new URL(AppConfig.healthUrl, window.location.origin), {
      headers: { Accept: "application/json" },
      cache: "no-store",
      signal: controller.signal,
    });
    // Enquanto o serviço sobe, o proxy do Render devolve 502/503 ou HTML.
    if (!response.ok) return "down";
    const payload = await response.json().catch(() => null);
    if (!payload) return "down";
    return payload.status === "ok" ? "ok" : "degraded";
  } catch {
    return "down";
  } finally {
    clearTimeout(timer);
  }
}

function setSearchLocked(locked, message) {
  const submit = document.querySelector('#search-form button[type="submit"]');
  submit.disabled = locked;
  submit.textContent = locked ? "Aguardando servidor…" : "Consultar";
  document.getElementById("prev-page").disabled = locked;
  document.getElementById("next-page").disabled = locked;
  if (locked) {
    setStatus("wait", "iniciando");
    ui.meta.textContent = message;
  }
}

function waitForBackend() {
  const startedAt = Date.now();
  setSearchLocked(true, "Conectando ao servidor…");
  return new Promise((resolve) => {
    const attempt = async () => {
      const state = await checkBackendHealth();
      if (state === "ok") {
        Backend.ready = true;
        setSearchLocked(false);
        setStatus("idle", "aguardando");
        ui.meta.textContent = "Informe um filtro para iniciar a consulta.";
        resolve();
        return;
      }
      const seconds = Math.round((Date.now() - startedAt) / 1000);
      const message =
        state === "degraded"
          ? `Servidor no ar, aguardando o banco de dados… (${seconds}s)`
          : `O servidor está iniciando, isso pode levar até um minuto… (${seconds}s)`;
      setSearchLocked(true, message);
      setTimeout(attempt, Backend.pollIntervalMs);
    };
    attempt();
  });
}
