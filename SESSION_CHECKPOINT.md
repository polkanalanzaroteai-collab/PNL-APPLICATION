# SESSION_CHECKPOINT — wznowienie sesji
Wersja 2.0 + SSOT | 2026-12-17 | stan początkowy, nie dowód wdrożenia

TASK_ID: PNL-E0-001
STEP_ID: E0.1
PHASE: E0
MODULE: MEMORY / SSOT
EXPECTED: prywatne repozytorium GitHub, trwały zapis dokumentacji i kontrolny odczyt.
ACTUAL: przygotowano lokalną dokumentację V2.0 oraz instrukcje SSOT i nadzoru. Nie potwierdzono aktualnego stanu docelowego repozytorium.
EVIDENCE: PROJECT_STATE.md, NEXT_TASK.md, DATA.md (audyt 17.12.2026).
STATUS: NOT_RUN dla wdrożenia; aktualny stan zdalny do sprawdzenia.
HEAD / snapshot / test log: niepotwierdzone.
COMPLETED: wcześniejszy odczyt Airtable, przygotowanie dokumentacji.
NEXT: odczytaj aktualny stan prywatnego repozytorium projektu; ustal brakujący krok E0.1 zgodnie z NEXT_TASK.md. Nie powtarzaj wykonanych czynności.
REQUIRED_CONTEXT: AGENTS.md, PROJECT_STATE.md, NEXT_TASK.md, CONTEXT_INDEX.md; następnie MEMORY.md, ROADMAP.md (E0), QUALITY.md, DATA.md (baseline), wyłącznie wymagane fragmenty.
BLOCKERS: brak potwierdzonej kanonicznej lokalizacji, HEAD, dostępu wszystkich agentów i testu wznowienia.

## Procedura zapisu i wznowienia
- GitHub jest nadrzędnym źródłem stanu technicznego i wykonawczego; Airtable pozostaje źródłem danych atrakcji. Drive przechowuje źródła, NotebookLM służy analizie kopii.
- Przy starcie porównaj checkpoint z bieżącym HEAD, statusem zadania i dowodami. Nowszy zweryfikowany stan ma pierwszeństwo. Jeżeli nie ma dostępu, oznacz zależny krok BLOCKED; nie odtwarzaj stanu z domysłów.
- Po istotnej zmianie zapisuj TASK_ID, STEP_ID, PHASE, MODULE, EXPECTED, ACTUAL, EVIDENCE, STATUS, COMPLETED, NEXT, REQUIRED_CONTEXT, BLOCKERS, timestamp, wersję danych i commit bazowy. Zapisuj również ścieżki wyników i testów oraz stan niezakończonych operacji.
- Wykonawcy zapisują wyniki w wydzielonych artefaktach lub gałęziach. Work jako Single Writer sprawdza dowody i aktualizuje PROJECT_STATE.md, NEXT_TASK.md i SESSION_CHECKPOINT.md spójnie, jednym autoryzowanym commitem, z kontrolą wersji i ponownym odczytem. Identyfikator commitu zapisu odczytaj z Git po zapisie; nie próbuj umieszczać w tym samym commicie jego własnego hasha.
- Przed ponowieniem operacji o nieznanym wyniku sprawdź stan docelowy. Nie nadpisuj nowszego stanu. Nie deklaruj PASS bez świeżych dowodów zgodnie z QUALITY.md.
- Po zmianie statusu zadania przekaż nadzorcy stan i dowód; PASS, CANCELLED i SUPERSEDED kończą odpowiednie przypomnienia, BLOCKED wstrzymuje zwykłe przypomnienie, DEFERRED wstrzymuje je do terminu.
