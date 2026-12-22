# PNL-E0-B3-FINAL-PROOF-001 — rzeczywista konkurencja zapisu i bilans B3
TASK_ID: PNL-E0-B3-FINAL-PROOF-001
STEP_ID: E0.1/B3
BASE_SHA: 730ff5896d5bbc9536311df9303f439c54389228
EXPECTED: uzupełnić brak zdalnej konkurencji zapisu T05/T08 i przypisać istniejące dowody do bramek B3, bez powtarzania testów.
ACTUAL: wykonano jedną rzeczywistą konkurencję dwóch zapisów GitHub na nowej izolowanej gałęzi, sprawdzono końcowy ref, niezmieniony main oraz istniejące logi CI i dowody przydziału. Brak płatnych zapytań i nowych uruchomień CI. 
STATUS: REVIEW (wynik wykonawcy; niezależny odbiór wymagany). PNL-APP-003 rev4 BLOCKED; to nie jest terminalny proof.

## Rzeczywista operacja T05/T08 — zdalny zapis
- [Izolowana gałąź](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/tree/qa/e0-b3-cas-001-20261222) utworzona z dokładnego main 730ff5896d5bbc9536311df9303f439c54389228; plik testowy `logs/PNL-E0-B3-CAS-001-isolated-marker.json`, bez zmian tasks.json, konfiguracji, workflow lub produkcji.
- Dwa niezależne commity mają dokładnie tego samego rodzica: [A](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/commit/a5e6082c7b4757927b71ec7a7a7b61472a699880) oraz [B](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/commit/067a3f2c1955574e74d0827a5550cfc6a9335562); każdy dodaje nieszkodliwy marker o odmiennym wyborze.
- Jedna równoczesna para wywołań aktualizacji tego samego ref: expected_sha=730ff5896d5bbc9536311df9303f439c54389228, force=false. A: connector isError=true, error_code=UNKNOWN, message="Action failed". B: success=true, message="Action completed." Nie ponawiano żadnego zapisu.
- Odczyt autorytatywnego ref GitHub po operacji: 067a3f2c1955574e74d0827a5550cfc6a9335562. Odczyt markera B zgodny bajt w bajt z zamierzoną treścią. main nadal 730ff5896d5bbc9536311df9303f439c54389228. Liczba Actions runs dla A/B: 0/0 w chwili kontroli. Gałąź i commity zachowano.
- Wniosek: rzeczywisty wynik konfliktu to jeden przyjęty zapis i brak nadpisania zwycięzcy przez przegrany zapis, bez wpływu na main. Connector ukrył konkretną przyczynę błędu A; nie można poświadczyć, że odrzucenie nastąpiło właśnie z powodu starego expected_sha, ani odtworzyć dokładnej kolejności po stronie serwera. Nie deklarować potwierdzenia dokładnego kodu błędu. Koordynator otrzymał niezależną akceptację Security Audit dla zachowania T05/T08 (jeden zwycięzca, brak nadpisania, main bez zmian); ponowienie zbędne.

## Bilans istniejących dowodów
| Warunek | Rzeczywisty dowód i zakres |
|---|---|
| T01/T02 router / spójny kontekst | [CI PR17](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/actions/runs/51066965314), job 157677436357: T01 aligned, T02 complete selective context (fixture), rzeczywisty candidate read/watch rev4 BLOCKED. Późniejsze rzeczywiste zdarzenie PR17 zostało odebrane przez Dot i przydzielono kolejny krok odrębnemu AI worker; [zapis dostarczenia](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/pull/17#issuecomment-7952416283), [wynik PR18](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/pull/18). Nie jest to sesja Codex/Gemini. |
| T03/T04 atomowy zapis i wznowienie | CI PR17: realne procesy lokalne w izolowanym katalogu, exclusive lock i nowy proces read. [run izolowany 51062509670](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/actions/runs/51062509670), ZIP 17548533620, dokładny proof/inventory z tego run w [PR17](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/pull/17); protected merge i canonical readback rev4 BLOCKED. |
| T05/T08 konkurencja i stara wersja | CI PR17: realna lokalna konkurencja procesów, jeden zapis; stara rev odrzucona. Zdalna izolowana operacja powyżej: jeden zapis przyjęty, drugi nie nadpisał; dokładny powód błędu UNKNOWN. |
| T06/T10 dowód i weryfikacja | [CI PR16](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/actions/runs/51065783460), job 157673398873, oraz CI PR17: odrzucenie niepowiązanych, zmienionych i nieautoryzowanych dowodów; pozytywne zamknięcie wyłącznie w fixture. PR16 dodaje solo-nopaid-v1, bez terminalnego raportu i bez poświadczenia konkretnego wyniku. |
| T07 izolacja zależności i błędów | CI PR17: dependency/corrupt-record isolation (lokalny fixture); brak udawania zdalnego testu usług. |
| T09 / watcher | CI PR17: odczyt bez Notebook, fixture QA, invalid closure/deferral retained, future deferral suppressed, malformed-record isolation; rzeczywisty output rev4 BLOCKER BLOCKED. B4 techniczny PASS ograniczony; niepotrzebny do runtime. |
| Ochrona i aktualność | [Ruleset 30009389](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/settings/rules/30009389) odczytany przez GitHub: active, default branch, deletion/non_fast_forward/pull_request; formalne required approvals=0 (solo polityka). state.py, test_state.py i CI workflow na main mają dokładnie te same GitHub blob SHA co zweryfikowany HEAD PR17: b4b3776df19f2bfd60ca42eee7059887a30acc59 / 29ef2e58f3466e370e7be23a5e02e70415d426b1 / 0022f72ab6f81dc8ae2d11fe40504f9a0b1c35f5. |
| Ciągłość | PR17 merge 79f4323942c898e9200a7f6c6eaf877a0aafe865, rzeczywiste zdarzenie 125a54a2-fe0a-11f1-811b-2d51120b51cb, wykonawca AI zwrócił PR18 HEAD bed0c54cbf36759ec78ae3cc2e3b487705bfdbaf; PR18 merge 730ff5896d5bbc9536311df9303f439c54389228, wynik inwentarza w repo. Dot event→wewnętrzny AI worker→wynik→odrębny Security Audit→merge; nie dowód bezpośredniego GitHub→Codex/Gemini. |

## Pozostałe warunki
- Niezależny Security Audit zaakceptował obserwowane zachowanie T05/T08; brak konkretnego kodu błędu pozostaje jawny. Nie ponawiać operacji.
- Przedłożony osobny terminalny proof jest wyłącznie propozycją powiązaną z rev4, źródłem przypisania i dowodami. Nie zmienia tasks.json statusu. Uzyskać actual CI powiązany z dokładnym PR/HEAD, niezależny raport Security Audit/Gemini oraz poświadczenie właściciela konkretnego wyniku i piny w oddzielonym chronionym środowisku. Decyzja architektury z PR15 nie jest terminalnym poświadczeniem. Nie tworzyć sztucznego Grok audit ani formalnego APPROVED.
- B3 BLOCKED, B4 ograniczony techniczny PASS; inwentarz zasobów PR18 zapisany, UNKNOWN nie jest deklaracją braku zasobu. Nie rozpoczynać budowy i nie powtarzać już wykonanych testów.

- Terminalne state.py write/read/watch wymaga autentycznego dostępu do GitHub i zaufanych pinów właściciela. Obecne zwykłe PR CI celowo nie dostarcza tych pinów; nie zapisywać terminalnego rekordu przed zatwierdzonym, odrębnym wykonaniem z bezpiecznym runtime. Brak takiej rzeczywistej walidacji nie może zostać zastąpiony fixture ani włączonym płatnym API.
