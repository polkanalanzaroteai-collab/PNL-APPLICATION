# Reverse Proof · 17.12.2026
TASK_ID PNL-APP-003 · STEP_ID E0.1/RP · STATUS FAIL  
EXPECTED – jednoznaczne wznowienie z GitHub, weryfikowalna współpraca i nadzór przed rozpoczęciem budowy.  
ACTUAL – GitHub i kopia analityczna są dostępne. Wznowienie daje sprzeczne wyniki. Można zamknąć przypomnienie bez recenzji. Budowa BLOCKED.  
EVIDENCE – [badana wersja main](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/tree/2fc93261b21503283701b65ef346a2922f2c1732). Wszystkie wiersze mają powyższy TASK_ID. Raport nie aktualizuje checkpointu ani danych produkcyjnych.

## Od rezultatu do polecenia

| STEP_ID | EXPECTED | ACTUAL | EVIDENCE | STATUS |
|---|---|---|---|---|
| 01 | Spis źródeł i połączeń | 14 dokumentów V2.0, baza Aplikacja, dostęp Work do GitHub i Drive. Notebook przez WWW | list_bases appP7v4byj9WrFeaP, odczyt 23 plików GitHub i dokumentu Drive | PASS |
| 02 | Prywatne repozytorium i dostęp | get_repo visibility private. Work i niezależna sesja QA odczytały main | repo 1500592046, commity 906899b i 2fc9326 | PASS |
| 03 | Dokumenty i poprawne odwołania | 14/14 oraz 4 pliki nadzoru. MEMORY.md i ROADMAP.md wymagane dodatkowo, oba NOT_FOUND | NEXT_TASK.md, AGENTS.md, CONTEXT_INDEX.md. 7 sum oryginałów zgodnych, w AGENT_WORKFLOW zgodny oryginalny fragment przed dodatkiem E0. 6 późniejszych dokumentów zgodnych z importem | FAIL |
| 04 | Jedna wersja stanu i Single Writer | tasks.json rev 0, BLOCKED, 8/14 i 404. PROJECT_STATE, SESSION_CHECKPOINT oraz NEXT_TASK mają PNL-E0-001 NOT_RUN. Rola Work jest argumentem tekstowym | DAILY_TASKS wskazuje PNL-APP-003. B1 i B2 historyczne. Brak dowodu zdalnej ochrony przez sam skrypt | FAIL |
| 05 | Kontekst zgodny z indeksem | STATE zwraca jedynie BLOCKERS i INTEGRATION_STATUS, bez QUALITY i dokumentów E0. Brak pełnych tras dla etapów | state.py read PNL-APP-003 Work, CONTEXT_INDEX.md | FAIL |
| 06 | Opcjonalna analiza z kontrolowanej kopii | 9 dokumentów z badanej wersji zgodnych z kopią Drive. Jedno źródło, ograniczony dostęp notatnika, krótki polski prompt i cytowania. Bez bezpośredniego MCP Notebook i bez dowodu automatycznej aktualizacji GitHub → Drive | [Drive](https://docs.google.com/document/d/1djqqXJSjFB1_sAp7lgnRJoHQOBi7c8-ML23ztADRFNs/edit), [Notebook](https://notebook.google.com/notebook/0dd20c1c-f620-4d03-a0be-f154ab691973), wersja źródłowa 2fc93261b21503283701b65ef346a2922f2c1732 | PASS |
| 07 | Nadzór nad zmianami i przypomnieniami | watch wypisuje wszystkie statusy poza PASS, bez rozróżnienia odroczeń i zamknięć. Nie potwierdzono aktywnego harmonogramu w dostępnej liście automatyzacji | SUPERVISOR.md, SESSION_CHECKPOINT.md, próba poniżej | FAIL |
| 08 | T01–T10 spełniają kryteria użytkownika | Skrypt odtwarza lokalny log. Rozszerzone próby wykazują błędy | Tabela i log poniżej | FAIL |
| 09 | Niezależne wznowienie i zgodność rezultatów | QA potwierdził dostęp oraz konflikt identyfikatorów i statusów | Odczyty QA z main, skróty blobów tasks.json fb9ae989, SESSION_CHECKPOINT.md 081ee046, NEXT_TASK.md 6b27870b, BLOCKERS.md f4048b75 | FAIL |

## Testy akceptacyjne

| STEP_ID | EXPECTED | ACTUAL | EVIDENCE | STATUS |
|---|---|---|---|---|
| T01 | Aktualny stan | Odczyt działa, zawartość nieaktualna | tasks.json wobec 14 plików i udanego MCP | FAIL |
| T02 | Minimalny kompletny kontekst | Brak wymaganych źródeł | read zwraca dwa pliki, por. 05 | FAIL |
| T03 | Wynik i trwały checkpoint | Kopia lokalna zapisuje next. Brak spójnego zapisu na main | test_state.py, SESSION_CHECKPOINT bez potwierdzonego HEAD | FAIL |
| T04 | Nowa sesja wznawia pracę | Nowy proces odtwarza próbkę, QA otrzymuje sprzeczne zadania | niezależny odczyt 09 | FAIL |
| T05 | Dwaj agenci nie nadpisują wyników | Lokalnie jeden zapis przyjęty. Dwie kopie przyjęły tę samą rewizję. Brak próby rywalizującego zapisu zdalnego | race i cloneA/B. Nie stwierdzono utraty danych | BLOCKED |
| T06 | Tylko zweryfikowany PASS kończy przypomnienie | Dwa obce pliki wystarczyły do wyciszenia watch | unrelated proof, brak recenzji | FAIL |
| T07 | BLOCKED zatrzymuje zależne operacje | Odczyt zależnego zadania odrzucony. Zmiana dowodu innego zadania zatrzymuje również niezależne | test_state.py T07 i independent read | FAIL |
| T08 | Starszy plik nie nadpisuje nowszego | Stara rewizja lokalna odrzucona. Brak zdalnego testu starego SHA | test_state.py T08, brak bezpiecznej próby zdalnej w tym audycie | BLOCKED |
| T09 | Brak Notebook nie zatrzymuje pracy | Odczyt, zapis i wznowienie działają w izolowanym katalogu bez integracji | state.py nie ma wywołań Notebook, test_state.py T03–T04 i T09 | PASS |
| T10 | Status wymaga adekwatnego dowodu | Wykrywa zmianę sumy, akceptuje niepowiązane dane | DATA.md i MAPS.md potraktowane jako wynik i QA | FAIL |

## Odtworzenie
W tymczasowym katalogu z badanej wersji uruchom python3 test_state.py. Porównaj wynik z local-tests.txt. Każdą dodatkową próbę rozpocznij od świeżej kopii. Nie uruchamiaj prób zapisu w głównym katalogu projektu.

- W dwóch procesach wywołaj równocześnie python3 state.py write PNL-APP-003 Work 0 ACTIVE A DATA.md next, w drugim zastąp A przez B. Powtórz w oddzielnych kopiach.
- Uruchom python3 state.py write PNL-APP-003 Work 0 PASS unverified DATA.md stop MAPS.md i python3 state.py watch. Kod 0 oznacza przyjęcie. Pusty wynik watch oznacza zniknięcie zadania.
- Dodaj niezależną kopię zadania pod kluczem independent z jedynym dowodem SHA-256 DATA.md. Zmień wyłącznie BLOCKERS.md i wykonaj python3 state.py read independent Work.
- Wstaw kolejno do próbki statusy poniżej z until 2099-01-01. Sprawdź obecność ID w watch.

```text
hash mismatch ['AGENT_WORKFLOW.md']
workflow prefix 323e5aa42bf2fce648475097a5b58ad7f6749f15b8eabcfe46b8a80c2e75a385
T01 E0 BLOCKED
T02 only two sources
T03 checkpoint written
T04 new process resumed
T05 other writer denied
T06 review required, reminder removed
T07 blocked prerequisite
T08 stale revision rejected
T09 offline read
T10 altered evidence rejected
 log identical True
PNL-APP-003 0 BLOCKED Sprawdzić B1 i pozyskać brakujące oryginały B2

docs ['BLOCKERS.md', 'INTEGRATION_STATUS.md']
race [0, 1] 1
unrelated proof 0 watch ''
independent read after unrelated change 1
CANCELLED listed by watch True
SUPERSEDED listed by watch True
DEFERRED listed by watch True
BLOCKED listed by watch True
cloneA revision 0 accepted True
cloneB revision 0 accepted True
```

## Kolejność napraw
1. Powiązać zadania E0 i PNL-APP-003, uzgodnić wymagane dokumenty i spójnie odświeżyć stan, blokady oraz manifest dowodów. Zachować historię w Git.
2. Przed PASS weryfikować zgodność dowodu z zadaniem i wersją oraz niezależną akceptację. Oddzielić błędy niezależnych zadań, dostosować router i nadzór do kontraktu.
3. Na izolowanej gałęzi sprawdzić konkurencyjne zapisy i starą wersję. Powtórzyć wznowienie w nowej sesji oraz niezależny odbiór. Do tego czasu nie rozpoczynać budowy.
