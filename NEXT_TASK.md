# Najbliższe zadanie · 19.12.2026 · rewizja 3 (kandydat do odbioru)
TASK_ID: PNL-APP-003
STEP_ID: E0.1
PHASE: E0
STATUS: BLOCKED
EXPECTED: spójne wznowienie pracy, kontrola współpracy i dowody T01–T10.
ACTUAL: B1/B2 zamknięte. B4 CANCELLED zakresu. Gemini API działa doradczo; pierwszy cykl harmonogramowy niepotwierdzony. Kandydat uproszczonego B3: lokalne T01–T10 i WATCH z fixture GitHub zaliczone; produkcyjny QA i automatyczna pętla niepotwierdzone.
EVIDENCE: [Raport B3 GitHub i koordynacja](./logs/PNL-APP-003-B3-GITHUB-2026-12-19.md), [blokady](./BLOCKERS.md), [integracje](./INTEGRATION_STATUS.md).
NEXT: Zweryfikować nowego kandydata GitHub QA i ochronę main; wykonać pełny automatyczny cykl koordynatora; po niezależnym QA odebrać B3.
REQUIRED_CONTEXT: AGENTS.md, PROJECT_STATE.md, CONTEXT_INDEX.md, SESSION_CHECKPOINT.md, MEMORY.md, ROADMAP.md (E0), QUALITY.md, SUPERVISOR.md, tasks.json. Do diagnozy T06 i T10 wymagane state.py, test_state.py i raport audytu.
Najpierw odtwórz błąd na odizolowanej kopii. Odrzuć niepowiązane pliki oraz samoocenę. Potwierdź, że błędna próba nie wycisza przypomnienia. Następnie zajmij się pozostałymi punktami B3. Nie zaczynaj budowy.

B4: automatyczna integracja NotebookLM/Google OAuth niewymagana. Historyczny [raport techniczny](./logs/PNL-APP-003-B4-PASS-2026-12-18.md) zachowany.
