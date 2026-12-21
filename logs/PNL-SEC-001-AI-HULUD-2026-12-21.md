# PNL-SEC-001 · E0 · Wstępny audyt AI-Hulud

Data: 2026-12-21 (Atlantic/Canary). Badany `main`: `498cebb8f3b2b07e79a31d2f88ae41c836a6650f`. Kontrolę statyczną wykonał odrębny audytor AI Security Audit, bez zmian w repozytorium i bez wykonywania jego kodu. Koordynator odnotował wynik. Raport jest częściowy; nie zastępuje niezależnego odbioru w GitHub.

## Dowody i ograniczenia

- Przejrzano wykazy zmian 16 commitów historii `main`: [porównanie GitHub](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/compare/a42636a81ec4b308487effe9a8f09e4174fc379b...498cebb8f3b2b07e79a31d2f88ae41c836a6650f). Pięć wskazanych ścieżek (`.github/setup.js`, `.claude/settings.json`, `.gemini/settings.json`, `.cursor/rules/`, `.vscode/tasks.json`) nie występowało w sprawdzonym zakresie. W sprawdzanych przebiegach i historii nie znaleziono odwołań do `deploy-pipeline-action`. Nie jest to stwierdzenie o wszystkich gałęziach i logach.
- Przejrzano [workflow koordynatora](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/blob/498cebb8f3b2b07e79a31d2f88ae41c836a6650f/.github/workflows/pnl-gemini-coordinator.yml) i [workflow smoke](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/blob/498cebb8f3b2b07e79a31d2f88ae41c836a6650f/.github/workflows/pnl-gemini-smoke.yml) jako tekst. Nie stwierdzono zewnętrznych kroków `uses:`, instalacji pakietów ani uruchamiania pobranych skryptów w tych plikach. Nie odczytywano wartości kluczy.
- [AGENTS.md](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/blob/498cebb8f3b2b07e79a31d2f88ae41c836a6650f/AGENTS.md#L17) i [TOOLS.md](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/blob/498cebb8f3b2b07e79a31d2f88ae41c836a6650f/TOOLS.md#L2-L10) nie są dowodem weryfikacji pochodzenia i wersji skilli faktycznie zainstalowanych w środowisku. Przed użyciem potrzebna jest inwentaryzacja źródeł, zatwierdzonych wersji i rzeczywistych uprawnień.
- Poza zakresem: otwarte PR-y, pozostałe gałęzie, środowiska uruchomieniowe, realnie zainstalowane skille i integracje MCP, efektywne uprawnienia agentów i zakresy kluczy, zewnętrzne potoki oraz historyczne logi i artefakty uruchomień.

## Reverse Proof / Chain-of-State

TASK_ID | STEP_ID | EXPECTED | ACTUAL | EVIDENCE | STATUS
--- | --- | --- | --- | --- | ---
PNL-SEC-001 | E0 | Niezależna kontrola repozytorium i środowisk przed uruchomieniem wykonawców | Audyt statyczny main wykonany w ograniczonym zakresie, bez sprawdzanych wskaźników w przejrzanym materiale. Zabezpieczenia wykonawcze nie zostały wdrożone ani zweryfikowane. | SHA i linki powyżej | BLOCKED dla uruchamiania wykonawców; brak pełnego dowodu

Następny krok: niezależny odczyt różnic dla dokładnego SHA dopuszczanego PR oraz bezpieczna, odczytowa inwentaryzacja rzeczywistej konfiguracji środowiska wykonawczego. Zmiana SHA lub konfiguracji wymaga kontroli zmienionych elementów. Nie zmieniono zasad odbioru, nie uznano B3 ani E0 za PASS.

## Kontrola różnic PR #3

Odrębny audytor wykonał odczyt [18 zmienionych ścieżek PR #3](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/pull/3/files) dla HEAD `9828590c659be420ce48cb417c69360a078cfd75` i bazy `498cebb8f3b2b07e79a31d2f88ae41c836a6650f`. W przejrzanym zakresie nie stwierdzono badanych wskaźników, zmian konfiguracji agentów ani nowych zależności pakietowych. Nowy workflow ma uprawnienie odczytu i kontrolę czasu; wersję zewnętrznej akcji wskazano pełnym SHA i sprawdzono w repozytorium jej wydawcy (nie audytowano jej wnętrza). Kodu nie uruchomiono ponownie. Wynik nie jest odbiorem B3 ani potwierdzeniem środowiska. Jeśli potrzebne będzie wykonanie, sprawdzić tylko konkretne, odizolowane środowisko: bez sekretów projektu, współdzielonych katalogów i zbędnych uprawnień, z ograniczoną komunikacją sieciową.

## Kontrola różnic PR #9

Niezależny audyt statyczny HEAD `9c4b55fae92078ae828f7dbe77b7ff3752adf396` względem bazy `498cebb8f3b2b07e79a31d2f88ae41c836a6650f`: [12 zmienionych plików](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/pull/9/files), w tym [workflow inwentaryzacji](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/blob/9c4b55fae92078ae828f7dbe77b7ff3752adf396/.github/workflows/pnl-e0-inventory.yml#L2-L71). W przejrzanym zakresie nie stwierdzono badanych wskaźników AI-Hulud ani niespodziewanych mechanizmów uruchamiania. Workflow ma uprawnienia odczytu, bez checkoutu, instalacji, dodatkowych sekretów projektu i wywołań modeli. Wyzwalacz to zatwierdzona zmiana pliku `tasks.json` na `main`; przy początkowym statusie `QUEUED` nie rozpoczyna pracy wykonawcy. Wynik inwentaryzacji może dojść do `REVIEW`, ale nie potwierdza niezależności recenzenta ani odbioru B3. Przed aktywacją ujednolicić dokumentację z ochroną głównej gałęzi i skontrolować pełny zakres niezależnie zatwierdzanej zmiany kolejki. Nie uruchomiono workflow, nie zweryfikowano środowiska uruchomieniowego i nie oznaczono pełnego PASS.

Aktualizacja: dla nowego HEAD `d943568dd14482f97f7b163f9b55537d71673dde` niezależnie sprawdzono tylko [różnice od poprzedniego audytu](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/compare/9c4b55fae92078ae828f7dbe77b7ff3752adf396...d943568dd14482f97f7b163f9b55537d71673dde). Nie stwierdzono nowych wskaźników w przejrzanym materiale. Nie zmieniono wyzwalacza ani uprawnień odczytu. Adapter wybiera najnowszy zgodny wynik dla SHA PR #3 i raportuje REVIEW, FAIL lub BLOCKED; nie uruchamia wykonawcy. Nie przeprowadzano prób w środowisku wykonawczym. Warunki odbioru B3 i wcześniejsze ograniczenia audytu bez zmian.
