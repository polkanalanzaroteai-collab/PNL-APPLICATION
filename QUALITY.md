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

## B3 · alternatywny odbiór bez płatnego Grok (decyzja 22.12.2026)
[Decyzja właściciela o architekturze](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/pull/15#issuecomment-7951985657) dopuszcza wyłącznie w E0.1/PNL-APP-003 niezależną recenzję Security Audit albo Gemini w trybie `solo-nopaid-v1`. To nie jest GitHub APPROVED, podpis modelu ani decyzja o przyjęciu konkretnego wyniku. Prawdziwy niezależny raport musi być odebrany poza wykonawcą, następnie właściciel umieszcza/poświadcza niezmienny JSON jako komentarz na PR wyniku. GitHub poświadcza konto właściciela, nie tożsamość modelu; właściciel zatwierdza pochodzenie i treść. Nie wolno generować zastępczego raportu ani ustawiać pinów na podstawie deklaracji wykonawcy. Raport zawiera TASK_ID, STEP_ID, stage, revision, source_commit, decision, proof_sha256, PR, SHA (HEAD), reviewer, advisory_only=true, STATUS=NO_ISSUE_FOUND, FINDINGS=[], artifacts (dokładne sumy z proof), review_source (rzeczywisty identyfikator/link recenzji).

W niezależnie kontrolowanym środowisku właściciel przypina SHA zweryfikowanego walidatora (`PNL_SOLO_NOPAID_TRUSTED_SHA`), blob wymaganego workflow CI (`PNL_SOLO_CI_WORKFLOW_BLOB`), hash SHA-256 dokładnego tekstu komentarza (`PNL_SOLO_NOPAID_REPORT_SHA256`), ID właściciela GitHub (`PNL_SOLO_NOPAID_OWNER_ID`) oraz hash kanonicznego poświadczenia konkretnego wyniku (`PNL_SOLO_OWNER_ATTESTATION_SHA256`, komplet pól `owner` w state.py). Recenzja JSON wskazuje mode=solo-nopaid-v1, report_comment_id, ci_run_id i reviewed_head oraz dotychczasowe pola powiązania. Bez realnego raportu, niezależnej kontroli pinów, aktualnego dokładnego CI, chronionego merge/ancestry i zgodnych plików dowodowych odbiór jest BLOCKED. Dotychczasowe ścieżki Grok i formalnego GitHub QA pozostają niezmienione. Wdrożenie tej opcji nie zamyka B3 ani nie zastępuje wymaganego rzeczywistego cyklu przydział→wykonanie→odbiór→zapis→kolejny krok.

Przed włączeniem live udokumentuj pochodzenie odebranego raportu od faktycznie odrębnego recenzenta oraz kontrolę pinów w chronionym środowisku oddzielonym od autora zmian. Sama etykieta źródła lub komentarz właściciela nie stanowi podpisu modelu. CI musi mieć potwierdzone powiązanie z dokładnym PR/HEAD w metadanych run albo jego uwierzytelnionym check suite; brak powiązania w obu źródłach blokuje odbiór. Nie zastępuj rzeczywistej recenzji testem fixture.
