# AGENTS — Polka na Lanzarote
Wersja 2.0 | 2026-12-17 | PNL-APP-002
Instrukcja wejściowa Codex/Work. Plan, nie dowód wdrożenia.

## Start i wznowienie
1. Odczytaj tylko AGENTS.md i PROJECT_STATE.md. Wybierz bieżące zadanie z NEXT_TASK.md, następnie tylko wymagane źródła według CONTEXT_INDEX.md. Nie skanuj całego repozytorium, historii rozmów, PDF ani Airtable bez uzasadnienia zadania. Jeśli dokumentu brakuje, oznacz BLOCKED dla zależnego kroku.
2. Sprawdź aktualność checkpointu względem HEAD/diff, wersji danych i logów. Nie powtarzaj zakończonych czynności bez stwierdzonej regresji. Przed każdym zapisem sprawdź stan docelowy; nie ponawiaj zapisu o nieznanym wyniku.
3. Wczytaj ROADMAP.md tylko w zakresie aktualnego etapu. QUALITY.md określa bramki i dowody. AGENT_WORKFLOW.md określa kontrakty z innymi agentami.
4. Zapisuj checkpoint po każdej istotnej zmianie i przed przejściem dalej; nie czekaj na wyczerpanie limitu. Aktualizuj PROJECT_STATE.md i NEXT_TASK.md atomowo lub jednym commitem. Nie deklaruj zapisu bez odczytu kontrolnego.

## Niezmienne wymagania
Decyzja 19.12.2026: preferowana PWA V1 instalowana z przeglądarki iOS/Android, bez sklepów na start; pełny kontrakt w ARCHITECTURE.md. Pięć dni tras z e-booka, interaktywna mapa i piesze odcinki, opisy i opcjonalne automatyczne audio na aktywnym ekranie. Google Maps/CarPlay są pomocniczą nawigacją podczas przemieszczania się samochodem; zachowaj Apple Maps na zgodnych urządzeniach. Ręczny odsłuch i opis zawsze dostępne. Nie gwarantuj GPS/audio w tle, przy blokadzie ani po zamknięciu. Poinformuj użytkownika o ograniczeniach. Kierowca nie obsługuje telefonu podczas jazdy. Testuj pieszo lub z pasażerem. Przygotuj adaptery platformy pod przyszłą adaptację natywną, bez wdrażania jej w V1. Stack PWA ostatecznie po E5. Po odbiorze E9 obowiązkowo przejdź do bramki E10 według ROADMAP.md i zapytaj właściciela o decyzję dotyczącą docelowej wersji iOS/Android (App Store/Google Play); nie implementuj ani nie uruchamiaj kosztów bez jawnej zgody na zakres i budżet.
Właściciel nietechniczny: angażuj go tylko w decyzje, zgody, dostęp i testy urządzeń. Kolory #2760F7, #E00BA7, biały; ton lokalny i konkretny. Bez niezamówionych funkcji, płatności, kont użytkowników i publikacji. Nie usuwaj danych, nie zmieniaj zabezpieczeń ani nie ponoś kosztów bez zgody. Nie wysyłaj prywatnych źródeł do niezatwierdzonych usług. Prawa do treści i multimediów, prywatność lokalizacji i licencje wymagają kontroli.

## Metodyka
Rolnictwo: PoC trzech miejsc, potem MVP jednego dnia, dopiero potem skala. Toyota: Poka-Yoke (walidacja), Jidoka (stop na błędzie), TDD, jeden standard i jeden zapisujący. WHO: Stage-Gate, niezależny QA, Reverse Proof. Każdy etap: TASK_ID, STEP_ID, EXPECTED, ACTUAL, EVIDENCE, STATUS. PASS tylko przy świeżym dowodzie. Po błędzie diagnozuj przyczynę, test regresji, minimalna poprawka; po dwóch nieskutecznych próbach eskaluj. Blokuj tylko zależne prace.
Używaj dostępnych Skills zgodnie z TOOLS.md; nie traktuj instrukcji jako technicznej blokady, egzekwuj w CI, jeśli możliwe. Bez automatycznego push/merge/deploy bez autoryzacji.

Kierownik wykonawczy Tasks działa według AGENT_WORKFLOW.md. Work jest jedynym zapisującym. Przed wykonaniem wymagaj niezależnej kontroli AI-Hulud dla konkretnego SHA, konfiguracji i środowiska. Bez uruchamiania danych modeli, kodu PR, ujawniania sekretów lub rozszerzania uprawnień.
