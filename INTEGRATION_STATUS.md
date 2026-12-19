# Integracje · 17.12.2026 · E0.1
GitHub MCP – publiczne repozytorium polkanalanzaroteai-collab/PNL-APPLICATION. Potwierdzono odczyt Work i QA oraz zapis Work. Dawny błąd 404 usunięty. Dowód w [raporcie](./logs/PNL-APP-003-REVERSE-PROOF-2fc9326.md).
Airtable MCP – list_bases potwierdziło Aplikacja appP7v4byj9WrFeaP. Bez zmian w danych.
[Drive](https://docs.google.com/document/d/1djqqXJSjFB1_sAp7lgnRJoHQOBi7c8-ML23ztADRFNs/edit) – 9 dokumentów z 2fc9326. [Gemini Notebook](https://notebook.google.com/notebook/0dd20c1c-f620-4d03-a0be-f154ab691973) – potwierdzono źródło, cytowania i ograniczony dostęp. To historyczna kopia. Nie założono automatycznej synchronizacji z GitHub.

## PNL-APP-003 · E0.1 · B4 · 18.12.2026 (historia; wymaganie CANCELLED 19.12.2026)
EXPECTED – bezpośredni odczyt metadanych notatnika i listy źródeł oraz odczyt po odnowieniu tokenu.
ACTUAL – B4 PASS w potwierdzonym zakresie: discovery pięciu narzędzi, get_notebook, list_sources i odczyty po wymuszonym odnowieniu OAuth (expires_in 3599). Dowód: [raport B4](./logs/PNL-APP-003-B4-PASS-2026-12-18.md). Odczyt treści read_source_content pozostaje BLOCKED przez early-access. Google OAuth Testing wymaga ponownej autoryzacji po 7 dniach od ostatniej zgody; dokładnego czasu wygaśnięcia nie potwierdzono. Brak niezależnego audytu QA; PASS dotyczy testów technicznych, nie pełnej funkcjonalności Notebook ani odbioru E0.
Autoryzacja istniejącym ADC odnowiona bez zmiany zakresów i publikacji aplikacji. Tokeny nie trafiły do Git ani raportu. Profil klienta udostępnia wyłącznie pięć narzędzi odczytowych; nie jest to ograniczenie OAuth do jednego notebooka.
Freefall (oddzielny test): Drive, open Safari i odczyt ekranu seq 244 potwierdziły Safari na pierwszym planie. Brak pointer lane nadal nie został usunięty; nie jest wymagany do polecenia open.

## Stan obowiązujący 19.12.2026
GitHub main SSOT (publiczny; bez sekretów i treści płatnych). Sites prywatny panel/projekcja; GitHub -> Sites pełna automatyczna synchronizacja niepotwierdzona. Gemini API bezpłatny, run 50538589581 (statyczna recenzja starego PR #1, advisory), PR #2 scalony 498cebb8; harmonogram 07:30/17:30 UTC bez przebiegu schedule. Claude opcjonalny: limit Free i brak aktywnego API; nie kupować ani nie ponawiać weryfikacji tożsamości. NotebookLM i Google OAuth/ADC wyłącznie dla NotebookLM poza ścieżką E0. Zachować projekt Gemini API.
