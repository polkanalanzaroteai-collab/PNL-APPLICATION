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
