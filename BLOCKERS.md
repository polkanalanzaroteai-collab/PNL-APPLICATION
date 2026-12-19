# Blokady · E0.1 · 17.12.2026
- B1 zamknięta dla Work i QA. Niezależny odczyt 4 plików oraz zapis i ponowny odczyt z main udokumentowane w historii i [audycie](./logs/PNL-APP-003-REVERSE-PROOF-2fc9326.md).
- B2 zamknięta. Osiem dokumentów z 906899b i sześć z 2fc9326. MEMORY.md i ROADMAP.md to uzupełnienia.
- B3 BLOCKED dla budowy. Naprawić kontrolę dowodów, router, izolację blokad i nadzór. Ponownie ocenić wznowienie oraz T01–T10 z niezależnym QA, w tym konkurencyjne zapisy w izolowanej gałęzi.
- B4 PASS w potwierdzonym zakresie: discovery pięciu narzędzi, get_notebook, list_sources i odczyty po wymuszonym odnowieniu OAuth (expires_in 3599). Dowód: [raport B4](./logs/PNL-APP-003-B4-PASS-2026-12-18.md). Odczyt treści read_source_content pozostaje BLOCKED przez early-access. Google OAuth Testing wymaga ponownej autoryzacji po 7 dniach od ostatniej zgody; dokładnego czasu wygaśnięcia nie potwierdzono. Brak niezależnego audytu QA; PASS dotyczy testów technicznych, nie pełnej funkcjonalności Notebook ani odbioru E0.


## Kandydat B3 · 19.12.2026 · rewizja 3 (gałąź izolowana)
TASK_ID: PNL-APP-003 | STEP_ID: E0.1/B3 | STATUS: BLOCKED
ACTUAL: odtworzono fałszywy PASS; kandydat naprawy przeszedł lokalne testy syntetyczne T01–T10. Nie odebrano E0.
EVIDENCE: [raport kandydata](./logs/PNL-APP-003-B3-CANDIDATE-2026-12-19.md).
NEXT: Niezależnie zweryfikować kandydata B3, zdalny konflikt HEAD, autoryzację i dowody przed merge. B4 pozostaje bez zmian.
