# Punkt wznowienia · 17.12.2026 · rewizja 1
TASK_ID: PNL-APP-003
STEP_ID: E0.1
PHASE: E0
STATUS: BLOCKED
EXPECTED: spójne wznowienie pracy, kontrola współpracy i dowody T01–T10.
ACTUAL: 14 dokumentów V2.0 na main, potwierdzony odczyt Work i QA, dodatkowe MEMORY.md i ROADMAP.md. Poprzedni audyt wykazał błędy. Brak odbioru końcowego.
EVIDENCE: [Reverse Proof](./logs/PNL-APP-003-REVERSE-PROOF-2fc9326.md), [integracje](./INTEGRATION_STATUS.md), [blokady](./BLOCKERS.md).
NEXT: Naprawić weryfikację dowodów PASS i niezależnej akceptacji QA przed zamykaniem przypomnień.
MODULE: MEMORY / SSOT
BASE_HEAD: 7fb54c530b578df4683d65e8008847d105c1fb1f
Wersję zapisu odczytaj z historii Git bieżącego pliku. Nie używaj BASE_HEAD jako bieżącego HEAD.
COMPLETED: B1 i B2 w zakresie odczytu i dokumentacji. Nie powtarzaj konfiguracji repozytorium ani tworzenia notatnika.
BLOCKERS: B3 blokuje budowę. B4 dotyczy tylko bezpośredniej integracji Notebook.
REQUIRED_CONTEXT: według NEXT_TASK.md i CONTEXT_INDEX.md.

## Procedura zapisu i wznowienia
- GitHub jest nadrzędnym źródłem stanu technicznego i wykonawczego; Airtable pozostaje źródłem danych atrakcji. Drive przechowuje źródła, NotebookLM służy analizie kopii.
- Przy starcie porównaj checkpoint z bieżącym HEAD, statusem zadania i dowodami. Nowszy zweryfikowany stan ma pierwszeństwo. Jeżeli nie ma dostępu, oznacz zależny krok BLOCKED; nie odtwarzaj stanu z domysłów.
- Po istotnej zmianie zapisuj TASK_ID, STEP_ID, PHASE, MODULE, EXPECTED, ACTUAL, EVIDENCE, STATUS, COMPLETED, NEXT, REQUIRED_CONTEXT, BLOCKERS, timestamp, wersję danych i commit bazowy. Zapisuj również ścieżki wyników i testów oraz stan niezakończonych operacji.
- Wykonawcy zapisują wyniki w wydzielonych artefaktach lub gałęziach. Work jako Single Writer sprawdza dowody i aktualizuje PROJECT_STATE.md, NEXT_TASK.md i SESSION_CHECKPOINT.md spójnie, jednym autoryzowanym commitem, z kontrolą wersji i ponownym odczytem. Identyfikator commitu zapisu odczytaj z Git po zapisie; nie próbuj umieszczać w tym samym commicie jego własnego hasha.
- Przed ponowieniem operacji o nieznanym wyniku sprawdź stan docelowy. Nie nadpisuj nowszego stanu. Nie deklaruj PASS bez świeżych dowodów zgodnie z QUALITY.md.
- Po zmianie statusu zadania przekaż nadzorcy stan i dowód; PASS, CANCELLED i SUPERSEDED kończą odpowiednie przypomnienia, BLOCKED wstrzymuje zwykłe przypomnienie, DEFERRED wstrzymuje je do terminu.
