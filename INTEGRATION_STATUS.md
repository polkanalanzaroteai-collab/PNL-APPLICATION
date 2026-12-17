# Integracje · 17.12.2026 · E0.1
GitHub MCP – prywatne repozytorium polkanalanzaroteai-collab/PNL-APPLICATION. Potwierdzono odczyt Work i QA oraz zapis Work. Dawny błąd 404 usunięty. Dowód w [raporcie](./logs/PNL-APP-003-REVERSE-PROOF-2fc9326.md).
Airtable MCP – list_bases potwierdziło Aplikacja appP7v4byj9WrFeaP. Bez zmian w danych.
[Drive](https://docs.google.com/document/d/1djqqXJSjFB1_sAp7lgnRJoHQOBi7c8-ML23ztADRFNs/edit) – 9 dokumentów z 2fc9326. [Gemini Notebook](https://notebook.google.com/notebook/0dd20c1c-f620-4d03-a0be-f154ab691973) – potwierdzono źródło, cytowania i ograniczony dostęp. To historyczna kopia. Nie założono automatycznej synchronizacji z GitHub.

## PNL-APP-003 · E0.1 · B4
EXPECTED – bezpośredni odczyt metadanych notatnika i listy źródeł.
ACTUAL – BLOCKED. Konsola Google Cloud wyświetliła „Dostęp do Google Cloud jest zablokowany” i wymóg 2SV na koncie marki. Lokalnie gcloud niedostępny w PATH, a środowisko wykonawcze nie rozwiązało nazwy notebook.googleapis.com. Codex CLI 0.176.0-alpha.10 odczytał [profil testowy](./config/notebook-mcp.toml) w izolowanym CODEX_HOME. Nie aktywowano profilu globalnie.
Po odblokowaniu sprawdzić istniejący projekt, warunki bezpłatnego użycia i notebook.googleapis.com. W profilu lokalnym PNL_GOOGLE_PROJECT oznacza identyfikator projektu, PNL_NOTEBOOK_TOKEN krótkotrwały token OAuth z bezpiecznego źródła. Nie zapisywać wartości w Git ani logach. Token gcloud wymaga odnowienia po godzinie. Odświeżanie nieprzetestowane. Najpierw sprawdzić dopuszczalny zakres tylko do odczytu. Nie rozszerzać uprawnień samodzielnie.
EVIDENCE – wymagane tools/list, get_notebook i list_sources dla notebooks/0dd20c1c-f620-4d03-a0be-f154ab691973 oraz odczyt po odnowieniu tokenu. Profil zawęża narzędzia klienta, nie ogranicza autoryzacji OAuth do jednego notatnika. [Google MCP](https://developers.google.com/notebook/docs/mcp).
