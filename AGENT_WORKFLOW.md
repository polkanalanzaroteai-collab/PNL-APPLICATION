# AGENT_WORKFLOW — współpraca niezależnych agentów
Tasks dzieli i przydziela pracę, weryfikuje wyniki, zleca poprawki i inicjuje kolejny cykl. Work/Codex wdraża, testuje i zapisuje. Gemini analizuje dane i dokumentację w potwierdzonym bezpłatnym limicie. Grok realizuje kod i diagnostykę w zatwierdzonym budżecie. Model może recenzować tylko cudze prace. Dot nadzoruje, Security Audit osobno sprawdza kod, AI-Hulud i środowisko.

| Rola | Wejście | Wyjście | Decyzja |
|---|---|---|---|
| MAPS | place_id, nazwa, link, fragment źródła | współrzędne, wejście/parking, URL, źródła | niepewny punkt -> BLOCKED |
| GEO | zatwierdzone MAPS, droga, typ atrakcji | parametry stref i scenariusze | bez pomiarów -> propozycja |
| CONTENT | fragment PDF, styl marki, place_id | opis 450, scenariusz audio, odnośnik | sprzeczność -> QA |
| AUDIO | zatwierdzony tekst, głos, licencja | plik, czas, checksum, wersja tekstu | bez praw/odsłuchu -> BLOCKED |
| QA | wyniki, kryteria, źródła | niezależny raport | PASS/FAIL/BLOCKED z dowodem |
| DATA | zatwierdzone wyniki, schema | scalony pakiet, walidator, diff | jedyny zapisujący do Airtable po autoryzacji |
| Codex | kontrakt, pakiet, stack | kod, testy, build, diff | blokuje wadliwy build |
| Work | paczka Tasks | zmiana, testy, dowody | jeden zapisujący |

MAPS i CONTENT niezależnie; GEO po MAPS, AUDIO po CONTENT. QA przed DATA; DATA scala według place_id i wersji źródła, nie według nazwy. Agenci zapisują oddzielne staging artifacts, nie edytują wspólnych rekordów. Jeden writer, kontrola wersji przed zapisem, idempotency key = TASK_ID + place_id + module + source_version; wykryj konflikt, nie nadpisuj. Wyniki w prywatnym repo/Drive, nie w czacie jako jedyne źródło.
## Koperta zadania i wyniku
TASK_ID, STEP_ID, role, place_id(s), source_version, required_context, expected_schema, forbidden_actions, acceptance, actual, evidence, status, next. Podaj tylko pola przypisane roli. Nie przekazuj całego e-booka ani bazy. Koordynator odbiera wynik, QA sprawdza dowody, FAIL wraca do wykonawcy z konkretnym błędem. Po dwóch nieskutecznych poprawkach eskaluj. Brak narzędzia = BLOCKED, kontynuuj niezależne role. Rejestruj czas i tokeny tylko jeśli mierzalne.

## E0 · PNL-APP-003
Przed zadaniem stosuj DAILY_TASKS.md i SUPERVISOR.md. GitHub main jest jedynym źródłem stanu technicznego. Airtable pozostaje źródłem atrakcji. Sumy oryginałów sprzed zmian zawiera original.sha256.

## Centrum Projektu Sites · 19.12.2026
Kontrakt rozwoju współpracy i niezależnego QA: [COLLABORATION_SITES.md](./COLLABORATION_SITES.md). Sites jest selektywnym interfejsem pracy, GitHub main pozostaje kanonicznym stanem. Odczyt ChatGPT potwierdzony; Claude/Gemini i synchronizacja do weryfikacji. Nie zmienia statusu E0/B3 ani NEXT.

## Kolejka E0
Jedyny rejestr to execution w tasks.json. QUEUED → ASSIGNED (Work rezerwuje ID, próbę i pliki jednym PR do aktualnego main po niezależnym audycie) → RUNNING (run ID, SHA, start) → REVIEW (wynik i testy) → PASS (uprawniony niezależny APPROVED dla aktualnego SHA, wymagane testy i kontrola bezpieczeństwa). Nigdy nie zatwierdzaj na podstawie samego logu. Wymagaj aktualnej bazy i odczytu po zapisie. Nie wznawiaj przy nieznanym wyniku.
FAIL → RETRY tylko po diagnozie, ze zwężonym zakresem w limicie prób. BLOCKED izoluje zależności; po limicie zatrzymaj zadanie. Bezpieczne odczyty bez wspólnych zapisów mogą działać równolegle. Po odbiorze Work zapisuje dowody, stan, NEXT i checkpoint atomowo; Tasks ponownie czyta main i wybiera następną gotową pracę. Nie przekazuj sekretów ani pełnych dokumentów. Model zwraca dane, nigdy polecenia do wykonania.

Adapter pnl-e0-inventory.yml obsługuje wyłącznie PNL-E0-PR3. Po akceptacji konfiguracji na main osobny zatwierdzony commit zmienia tylko status QUEUED na ASSIGNED i attempts z 0 na 1. Push uruchamia odczyt metadanych. Brak zapisu, oceny tożsamości i automatycznego PASS. Wynik wymaga osobnego sprawdzenia logów T01–T10 i uprawnień recenzenta. Nie cofaj licznika. Pozostałe kanały wymagają weryfikacji.

## Przekazanie do Dot
Tasks prowadzi pracę bez oczekiwania na następny termin. Przy niedostępności kanału przed startem wybierz innego uprawnionego wykonawcę w budżecie lub niezależne zadanie. Po niepewnym starcie najpierw ustal stan. Nie ponawiaj symulacji. Dot odbiera nowe dowody przez istniejący PR i kontroluje bezczynność. Brak potwierdzenia nie jest odbiorem. Odczytowa analiza w Plus nie zastępuje formalnego QA. Przy niezmienionych danych nie generuj ponownie tej samej paczki.

INVENTORY wykonano już w sesji Work. Nie cofaj REVIEW do QUEUED. Adapter nie przejął tej pracy. Dla nowego zlecenia potrzebny jest odrębny identyfikator i przegląd obsługi tego ID.
