const AppConfig = {
  apiBase: window.APP_API_BASE || "/api",
  healthUrl: window.APP_HEALTH_URL || "/health",
  defaultLimit: 20,
  ufs: [
    "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO", "MA", "MG", "MS",
    "MT", "PA", "PB", "PE", "PI", "PR", "RJ", "RN", "RO", "RR", "RS", "SC",
    "SE", "SP", "TO",
  ],
};
AppConfig.desktopHint = "http://localhost:8000";
