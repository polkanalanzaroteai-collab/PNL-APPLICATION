# Pamięć projektu · Polka na Lanzarote
## Decyzje obowiązujące
GitHub polkanalanzaroteai-collab/PNL-APPLICATION, main, jest źródłem stanu technicznego i wykonawczego. Work/Codex jako jeden uprawniony writer scala zweryfikowane wyniki. Koordynator to osobne zadanie nadzorcze; pełny automatyczny dispatch niepotwierdzony. Sites jest projekcją, Gemini doradza przez API, Claude/Grok opcjonalne. Repo jest publiczne; bez sekretów, danych prywatnych i treści płatnych. Każdy agent podaje bazową wersję i dowody. Przed zapisem odczytaj HEAD. Przy konflikcie zatrzymaj zapis, porównaj zmiany i nie używaj force. Po zapisie potwierdź wersję i treść.
Airtable Aplikacja jest źródłem atrakcji. Dane łącz po place_id i wersji. Nie zakładaj, że 111 deklarowanych miejsc i 76 rekordów oznacza 35 braków. Drive przechowuje dokumenty, a Notebook analizuje kopie. Awaria Notebook nie blokuje projektu.
## Historia decyzji · 17.12.2026
- 906899b – stan roboczy i pierwszych osiem źródeł. 2fc9326 – sześć pozostałych. MEMORY.md i ROADMAP.md są późniejszym uzupełnieniem na podstawie V2.0.
- PNL-E0-001 to identyfikator początkowej instrukcji E0.1. Jej otwarty zakres pamięci prowadzi Work jako PNL-APP-003. Nie twórz drugiego zadania ani nowego repozytorium.
- 7fb54c5 – [audyt](./logs/PNL-APP-003-REVERSE-PROOF-2fc9326.md). Test lokalny i wznowienie przez niezależnego agenta mają różny zakres. Sam hash dowodzi integralności pliku. Work i QA sprawdzają też związek dowodu z zadaniem, wynikiem i wersją.
## Wznowienie
Odczytaj AGENTS.md, PROJECT_STATE.md, NEXT_TASK.md i CONTEXT_INDEX.md. Porównaj SESSION_CHECKPOINT.md z tasks.json oraz aktualnym HEAD. Przy rozbieżności najpierw ustal właściwy stan na podstawie historii i dowodów. Po zmianie zapisuj tę samą rewizję w jednym commicie. Poprzednie wersje odtwarzaj przez historię Git.

19.12.2026: B4 CANCELLED zakresu, nie ponawiać Google OAuth/ADC na potrzeby NotebookLM. Wariant GitHub-native B3 do niezależnej kontroli; nie zmienia bramek E0–E10.
