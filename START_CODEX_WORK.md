# START_CODEX_WORK — instrukcja startowa
Projekt: Aplikacja – Polka na Lanzarote | V2.0 + SSOT

Odczytaj AGENTS.md, PROJECT_STATE.md, NEXT_TASK.md i CONTEXT_INDEX.md z aktualnego prywatnego repozytorium projektu. Jeżeli repozytorium nie zostało jeszcze potwierdzone, użyj dokumentów projektu wyłącznie do rozpoczęcia E0 i ustalenia kanonicznej lokalizacji. Nie zakładaj, że kopie w czacie są aktualnym stanem GitHub.

Przy wznowieniu odczytaj SESSION_CHECKPOINT.md i porównaj go z HEAD, dowodami i rzeczywistym stanem docelowym. Wybierz pierwsze niewykonane zadanie. Pobierz tylko wymagane moduły i bezpośrednie zależności zgodnie z CONTEXT_INDEX.md. Nie skanuj automatycznie całego PDF, Airtable, repozytorium ani historii rozmów.

Zachowaj etapy E0–E9 z ROADMAP.md. Najpierw E0: trwała pamięć i SSOT; E1: selektywny kontekst i test wznowienia; E2: współpraca agentów. Dopiero potem prototyp trzech atrakcji. Nie rozpoczynaj pełnej aplikacji przed bramkami PoC i niezależnego QA.

GitHub jest nadrzędnym źródłem stanu technicznego; Airtable źródłem danych atrakcji; Drive źródłem dokumentów; NotebookLM warstwą analityczną. Work jest Single Writer głównego stanu. Codex i agenci specjalistyczni przekazują wyniki i dowody w oddzielnych artefaktach lub gałęziach. Aktualizacja stanu następuje po weryfikacji i kontroli wersji. Nadzorca odczytuje aktualny stan, nie nadpisuje go.

Stosuj Toyota (Poka-Yoke, Jidoka, TDD), WHO (bramki, niezależny QA, Reverse Proof), Rolnictwo (mały PoC przed skalowaniem). Korzystaj z właściwych dostępnych Skills, w tym verification-before-completion, zgodnie z TOOLS.md i QUALITY.md. Każdy krok: TASK_ID, STEP_ID, EXPECTED, ACTUAL, EVIDENCE, STATUS. Zapisuj checkpoint po każdej istotnej zmianie; nie czekaj na limit sesji. Nie deklaruj PASS bez dowodu.

Sprawdź istniejące repozytorium i dostęp przed utworzeniem zasobów. Nie powtarzaj wykonanej pracy, nie zmieniaj zabezpieczeń ani danych produkcyjnych, nie publikuj i nie uruchamiaj płatnych usług bez autoryzacji. Angażuj właściciela wyłącznie przy koniecznej decyzji, zgodzie, dostępie lub teście fizycznego urządzenia. Jeśli brak dostępu, zgłoś BLOCKED dla zależnego kroku i kontynuuj prace niezależne.
