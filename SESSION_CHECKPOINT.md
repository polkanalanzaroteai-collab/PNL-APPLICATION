# Punkt wznowienia · 19.12.2026 · rewizja 3 (kandydat do odbioru)
TASK_ID: PNL-APP-003
STEP_ID: E0.1
PHASE: E0
STATUS: BLOCKED
EXPECTED: spójne wznowienie pracy, kontrola współpracy i dowody T01–T10.
ACTUAL: B1/B2 zamknięte. B4 CANCELLED zakresu. Gemini API działa doradczo; pierwszy cykl harmonogramowy niepotwierdzony. Kandydat uproszczonego B3: lokalne T01–T10 i WATCH z fixture GitHub zaliczone; produkcyjny QA i automatyczna pętla niepotwierdzone.
EVIDENCE: [Raport B3 GitHub i koordynacja](./logs/PNL-APP-003-B3-GITHUB-2026-12-19.md), [blokady](./BLOCKERS.md), [integracje](./INTEGRATION_STATUS.md).
NEXT: Zweryfikować nowego kandydata GitHub QA i ochronę main; wykonać pełny automatyczny cykl koordynatora; po niezależnym QA odebrać B3.
MODULE: MEMORY / SSOT
BASE_HEAD: 498cebb8f3b2b07e79a31d2f88ae41c836a6650f
Wersję zapisu odczytaj z historii Git bieżącego pliku. Nie używaj BASE_HEAD jako bieżącego HEAD.
COMPLETED: B1 i B2 w zakresie odczytu i dokumentacji. Nie powtarzaj konfiguracji repozytorium ani tworzenia notatnika.
BLOCKERS: B3 / niezależny QA i automatyczna pętla; B4 CANCELLED zakresu.
REQUIRED_CONTEXT: według NEXT_TASK.md i CONTEXT_INDEX.md.

## Procedura zapisu i wznowienia
- GitHub jest nadrzędnym źródłem stanu technicznego i wykonawczego; Airtable pozostaje źródłem danych atrakcji. Drive przechowuje źródła, NotebookLM służy analizie kopii.
- Przy starcie porównaj checkpoint z bieżącym HEAD, statusem zadania i dowodami. Nowszy zweryfikowany stan ma pierwszeństwo. Jeżeli nie ma dostępu, oznacz zależny krok BLOCKED; nie odtwarzaj stanu z domysłów.
- Po istotnej zmianie zapisuj TASK_ID, STEP_ID, PHASE, MODULE, EXPECTED, ACTUAL, EVIDENCE, STATUS, COMPLETED, NEXT, REQUIRED_CONTEXT, BLOCKERS, timestamp, wersję danych i commit bazowy. Zapisuj również ścieżki wyników i testów oraz stan niezakończonych operacji.
- Wykonawcy zapisują wyniki w wydzielonych artefaktach lub gałęziach. Work jako Single Writer sprawdza dowody i aktualizuje PROJECT_STATE.md, NEXT_TASK.md i SESSION_CHECKPOINT.md spójnie, jednym autoryzowanym commitem, z kontrolą wersji i ponownym odczytem. Identyfikator commitu zapisu odczytaj z Git po zapisie; nie próbuj umieszczać w tym samym commicie jego własnego hasha.
- Przed ponowieniem operacji o nieznanym wyniku sprawdź stan docelowy. Nie nadpisuj nowszego stanu. Nie deklaruj PASS bez świeżych dowodów zgodnie z QUALITY.md.
- Po zmianie statusu zadania przekaż nadzorcy stan i dowód; PASS, CANCELLED i SUPERSEDED kończą odpowiednie przypomnienia, BLOCKED wstrzymuje zwykłe przypomnienie, DEFERRED wstrzymuje je do terminu.

B4: automatyczna integracja NotebookLM/Google OAuth niewymagana. Historyczny [raport techniczny](./logs/PNL-APP-003-B4-PASS-2026-12-18.md) zachowany.
