# QUALITY — bramki, testy, Reverse Proof
TASK_ID | STEP_ID | EXPECTED | ACTUAL | EVIDENCE (ścieżka, wersja, data, log) | STATUS (PASS/FAIL/BLOCKED/NOT_RUN). Nie zapisuj PASS bez świeżego dowodu; nie myl instrukcji z wdrożeniem. Reverse Proof: odczyt stanu docelowego -> test -> diff -> wymaganie -> zakazy i brak niezamówionych zmian. Niezależny QA sprawdza dowody, nie tylko raport wykonawcy. Jeśli brak niezależnego agenta, oznacz ograniczenie.
TDD red/green/refactor; po awarii systematic-debugging, test regresji i minimalna naprawa; dwie nieskuteczne próby -> eskalacja. Izolowana gałąź/worktree, małe zmiany, rollback, CI bramki gdy dostępne. Nie ponawiaj zapisu o nieznanym wyniku. Nie wykonuj nieautoryzowanych merge/push/deploy.
## Macierz testów (wszystkie NOT_RUN dla aplikacji)
| ID | Oczekiwany wynik | Dowód |
|---|---|---|
| Q01 | instalacja PWA z Safari/Chrome na iOS/Android | HTTPS, build + fizyczne urządzenia |
| Q02 | piesza mapa/odcinek wewnątrz PWA, Google/Apple Maps prawidłowe cele, parkingi i kolejność segmentów | test mapy, linków i urządzeń |
| Q03 | GPS foreground, powrót po Google Maps/lock, świadome ograniczenia tła | log zdarzeń i urządzenia; bez wymagania GPS w tle |
| Q04 | audio foreground opt-in, właściwy punkt, cooldown, kolejka, pause/reentry, ręczny fallback i autoplay | log i odsłuch |
| Q05 | brak zgody, niedokładność, offline, force quit | udokumentowany fallback/ograniczenia |
| Q06 | brak fałszywych aktywacji próbki | min. 3 powtórzenia kluczowych scenariuszy/urządzenie |
| Q07 | dane integralne, kompletność offline, bezpieczna aktualizacja i rollback | test walidatora + manifest + tryb samolotowy/utrata cache |
| Q08 | pełny dzień, potem pięć dni | scenariusz end-to-end |
| Q09 | prywatność, prawa, dostępność, bateria | raport i pomiary, uzgodnione progi |
| Q10 | selektywne wznowienie pracy | test osobnej sesji, lista odczytów |
| Q11 | brak konfliktów agentów i powtórzeń | próba single writer, konflikt wersji |
| Q12 | beta PWA, dostęp kupujących, HTTPS, bezpieczne kody, odwołanie online, zwroty i prawidłowy komunikat ograniczeń | testy autoryzacji i wydania, niezależny odbiór |
Symulator nie zastępuje urządzenia. Testy terenowe pieszo lub z pasażerem. Brak dowodu = BLOCKED. Krytyczny błąd blokuje wydanie; nie obniżaj wymagań bez decyzji. Przed publikacją odczytaj docelowy build, sprawdź prywatność/uprawnienia/prawa, uzyskaj zgodę właściciela, przygotuj rollback i monitoring. Wszystkie progi nieustalone uzgodnić przed odbiorem.

Dla PWA V1 publikacja poza sklepami. Testuj CarPlay jako zewnętrzne narzędzie Google Maps wyłącznie na postoju lub z pasażerem; nie wymagaj integracji PWA z CarPlay. Test utraty foreground ma dowieść bezpiecznego ograniczenia i wznowienia, nie aktywacji audio w tle. Dopuszczenie sklepu natywnego i jego dodatkowe testy/zasady płatności wyłącznie w przyszłym, osobno autoryzowanym zakresie. Wszystkie Q pozostają NOT_RUN do czasu rzeczywistych testów; ta aktualizacja kontraktu nie zamyka B3 ani T01–T10.
