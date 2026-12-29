# AGENT_WORKFLOW — współpraca niezależnych agentów
Koordynator Work przydziela zadania i kontroluje zależności; Codex implementuje. Claude/Gemini/NotebookLM/TTS są kandydatami, nie aktywnymi połączeniami. Nie kupuj usług ani nie przekazuj prywatnych źródeł bez zgody. Jeśli brak wieloagentowości, realizuj role kolejno, zaznacz brak niezależnego audytu.

| Rola | Wejście | Wyjście | Decyzja |
|---|---|---|---|
| MAPS | place_id, nazwa, link, fragment źródła | współrzędne, wejście/parking, URL, źródła | niepewny punkt -> BLOCKED |
| GEO | zatwierdzone MAPS, droga, typ atrakcji | parametry stref i scenariusze | bez pomiarów -> propozycja |
| CONTENT | fragment PDF, styl marki, place_id | opis 450, scenariusz audio, odnośnik | sprzeczność -> QA |
| AUDIO | zatwierdzony tekst, głos, licencja | plik, czas, checksum, wersja tekstu | bez praw/odsłuchu -> BLOCKED |
| QA | wyniki, kryteria, źródła | niezależny raport | PASS/FAIL/BLOCKED z dowodem |
| DATA | zatwierdzone wyniki, schema | scalony pakiet, walidator, diff | jedyny zapisujący do Airtable po autoryzacji |
| Codex | kontrakt, pakiet, stack | kod, testy, build, diff | blokuje wadliwy build |
| Work | checkpoint, indeks, raporty | decyzje, harmonogram, kolejny task | nie powtarza zadań |

MAPS i CONTENT niezależnie; GEO po MAPS, AUDIO po CONTENT. QA przed DATA; DATA scala według place_id i wersji źródła, nie według nazwy. Agenci zapisują oddzielne staging artifacts, nie edytują wspólnych rekordów. Jeden writer, kontrola wersji przed zapisem, idempotency key = TASK_ID + place_id + module + source_version; wykryj konflikt, nie nadpisuj. Wyniki w prywatnym repo/Drive, nie w czacie jako jedyne źródło.
## Koperta zadania i wyniku
TASK_ID, STEP_ID, role, place_id(s), source_version, required_context, expected_schema, forbidden_actions, acceptance, actual, evidence, status, next. Podaj tylko pola przypisane roli. Nie przekazuj całego e-booka ani bazy. Koordynator odbiera wynik, QA sprawdza dowody, FAIL wraca do wykonawcy z konkretnym błędem. Po dwóch nieskutecznych poprawkach eskaluj. Brak narzędzia = BLOCKED, kontynuuj niezależne role. Rejestruj czas i tokeny tylko jeśli mierzalne.

## E0 · PNL-APP-003
Przed zadaniem stosuj DAILY_TASKS.md i SUPERVISOR.md. GitHub main jest jedynym źródłem stanu technicznego. Airtable pozostaje źródłem atrakcji. Sumy oryginałów sprzed zmian zawiera original.sha256.

## Centrum Projektu Sites · 19.12.2026
Kontrakt rozwoju współpracy i niezależnego QA: [COLLABORATION_SITES.md](./COLLABORATION_SITES.md). Sites jest selektywnym interfejsem pracy, GitHub main pozostaje kanonicznym stanem. Odczyt ChatGPT potwierdzony; Claude/Gemini i synchronizacja do weryfikacji. Nie zmienia statusu E0/B3 ani NEXT.

## P0 · PNL-MODEL-FALLBACK-001 / P0-GH-FIX · kandydat do audytu

Sites v4 przydziela pracę i wystawia niepowtarzalny nonce. Dot wybiera zadanie,
wysyła komentarz z konta właściciela i weryfikuje dowody. Komentarz poświadcza
alokację, GitHub nie odpytuje Sites. Tylko Codex zmienia kod. Bez zmian bramek,
wdrożenia i dotychczasowych ról. Włączenie dopiero po niezależnym Security Audit
i zgodzie właściciela na zakres uprawnień, koszty i dostawcę.

Otwarty PR z prefiksem tytułu `[PNL-DOT/2] `. Komentarz `PNL-DOT/2 ` + JSON
według Python json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=True).
digest jest SHA256 hex UTF-8 obiektu bez digest. Pozostałe pola to task i step
(publiczne kody), base (SHA main), pr (numer), issued i expires (Unix UTC, do 300 s),
nonce i grant (po 32 małe cyfry hex), provider (gemini lub grok), kind (map,
links lub translation), point (P1 Campesino, P2 Montaña Colorada z oddzielnymi
przystankami 603 i 605, P3 Los Pocillos). Tylko stałe źródła z workflow.

PNL_GEMINI_GRANT lub PNL_GROK_GRANT to JSON właściciela na serię, domyślnie brak.
id odpowiada grant, provider i pr jak wyżej, owner to numer właściciela,
enabled ma wartość true, from i until to Unix UTC (do godziny), calls 1–3,
max_output 1–512 tokenów. funding VERIFIED-FREE wymaga zerowych budget_micro_usd
i max_call_micro_usd, VERIFIED-FUNDED wymaga pokrycia wszystkich wywołań.
Właściciel wcześniej potwierdza limit darmowy albo środki i konserwatywny koszt
całego żądania z rozumowaniem. Bez automatycznych dopłat. Jeśli nie da się
zagwarantować limitu lub wyłącznej kontroli właściciela nad grantem, nie włączaj.
Grant jest stały w oknie. Każda rezerwacja zużywa jedno wywołanie nawet po awarii.

Pilot wymaga ciągłej historii workflow do 100 uruchomień, zachowanych artefaktów
i niezmiennej tożsamości workflow. Brak dowodu blokuje. Bez ponawiania po
rezerwacji lub UNKNOWN. Przed odświeżeniem Dot sprawdza zakończenie poprzedniego
run i pominięcie kroku rezerwacji. Zachowuje nonce, aktualizuje czas i digest.
admission to lokalna walidacja, request_started to lokalna próba wysłania.
Dopiero response_id z odpowiedzi identyfikuje wywołanie dostawcy.

Dot subskrybuje też komentarze bota. PNL-TERMINAL/2 zawiera kolejno run ID,
próbę, status, SHA256 terminal.json, SHA256 kanonicznego result lub minus i ID
artefaktu. Dot sprawdza natywne wykonanie, workflow, SHA, PR, nonce, digest,
oba skróty i źródła. Brak potwierdzenia callbacku wymaga odczytu artefaktu.
date oznacza dzień komentarza UTC. URL nie dowodzi dostępności ani GPS.
Odbiór po synchronizacji wymaga jednego niezależnie sprawdzonego pilota P1–P3.
