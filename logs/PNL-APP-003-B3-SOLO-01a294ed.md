# B3 · próba przed scaleniem

Sesja Codex 01a294ed-decf-7b80-8178-cb64a7239a16 · gałąź b3-solo-candidate-01a294ed.
Punktem wznowienia jest commit zawierający ten log.

PNL-APP-003 | E0.1/B3 | spójne testy, niezależna recenzja i decyzja właściciela | lokalna symulacja działa, brak autentycznych poświadczeń | test_state.py i log poniżej | BLOCKED

GitHub przy starcie: main 498cebb8f3b2b07e79a31d2f88ae41c836a6650f,
PR #3 otwarty, baza tej zmiany 9828590c659be420ce48cb417c69360a078cfd75.
[Run 50605053336](https://github.com/polkanalanzaroteai-collab/PNL-APPLICATION/actions/runs/50605053336)
zakończył się sukcesem dla bazy. Nie obejmuje tego commita.

Próba preview_b3 sprawdza dowody przed scaleniem. Nie zapisuje stanu.
Produkcja nadal wymaga validate_review i verify_github_review, w tym formalnego
APPROVED, uprawnień, merge oraz kontroli head/merge/main. Brak zgody na merge.
Reguła 30009389 bez zmian, jej bieżącego egzekwowania nie sprawdzano.

Brakuje zaufanego źródła poza kontrolą wykonawcy. Musi potwierdzić pełną listę
modeli współtworzących wersję i tożsamość recenzenta na podstawie historii wykonania,
a także odczytać bezpośrednio uwierzytelnioną wiadomość właściciela z czatu,
sprawdzić nadawcę, identyfikator wiadomości i aktualność decyzji. Decyzja o odbiorze
musi wskazywać zadanie, krok, rewizję, pełny SHA, skrót dowodu, numer i próbę
uruchomienia B3 oraz skrót treści recenzji. Zgoda na metodę nie wystarcza.
authenticated_b3_evidence zawsze odmawia poza symulacją. Brak produkcyjnego
zapisu i synchronizacji między gałęziami. Nie zmieniono stanu projektu.
Następny krok: niezależna recenzja tego commita przez inny model.

## Lokalne testy na zmienionym kodzie

Pierwsza próba po dodaniu testu: exit 1, AttributeError (brak preview_b3).
Końcowe python3 -B test_state.py, exit 0. Wszystkie odpowiedzi API, modele
i decyzje poniżej są symulowane. Identyfikatory blobów Git testowanych plików:

```text
state.py fce0742d0338b190b71ed2926f947bd67b72cfba
test_state.py f80481b7672151c87801485961aeb40cac0a3814
T01 current state aligned with assignment
T02 complete selective context, roadmap section only
T03 atomic local result, checkpoint and exclusive lock
T04 new process resumes
T05 unauthorized local writer denied; race one winner
SIM rejected: authenticated B3 evidence unavailable
SIM consistent evidence accepted for preview only
SIM rejected: owner decision missing or mismatched
SIM rejected: missing model provenance or self-review
SIM rejected: proof not bound to assignment
SIM rejected: stale task snapshot
SIM mutate head_sha SIM rejected: owner decision missing or mismatched
SIM mutate TASK_ID SIM rejected: owner decision missing or mismatched
SIM mutate findings SIM rejected: owner decision missing or mismatched
SIM mutate revision SIM rejected: model review mismatch
SIM mutate head_sha SIM rejected: B3 run mismatch
SIM mutate conclusion SIM rejected: B3 run mismatch
SIM mutate run_attempt SIM rejected: model review mismatch
SIM mutate sha SIM rejected: reviewed or canonical artifact differs from local evidence
SIM tasks.json unchanged; WATCH retained
T06 unrelated proof, no trust, self-review, read-only or mismatched reviewer, dismissed/stale/unbound approval, unmerged result, unprotected main, divergent merge and changed canonical artifact rejected; mock GitHub approval closes
T07 dependency and corrupt-record isolation
T08 stale local revision rejected
T09 read without NotebookLM (mock GitHub QA)
T10 tampered artifact causes PASS to reappear as blocker
WATCH invalid closure and deferral retained, bound future deferral suppressed, malformed-record isolation
```

## Po pierwszej recenzji Gemini

Gemini zgłosił REQUEST_CHANGES dla 9ecbf37875a5770727ce9cef222bf87f8b7b9f12.
Dodano kontrolę otwartego PR, jego związku z Actions, źródła i autora w dowodach,
rozbieżnej historii i lokalnej podmiany artefaktu. Produkcyjny zapis pozostaje wyłączony
dla tej próby. Kolejny krok to niezależna ocena poprawionej wersji.

PNL-APP-003 | E0.1/B3 | ponowna próba | lokalnie exit 0 | symulacja poniżej | BLOCKED

```text
T01 current state aligned with assignment
T02 complete selective context, roadmap section only
T03 atomic local result, checkpoint and exclusive lock
T04 new process resumes
T05 unauthorized local writer denied; race one winner
SIM rejected: authenticated B3 evidence unavailable
SIM consistent evidence accepted for preview only
SIM rejected: owner decision missing or mismatched
SIM rejected: missing model provenance or self-review
SIM rejected: proof not bound to assignment
SIM rejected: stale task snapshot
SIM rejected: result artifact hash mismatch
SIM mutate sha SIM rejected: B3 PR mismatch
SIM mutate state SIM rejected: B3 PR mismatch
SIM mutate number SIM rejected: B3 run mismatch
SIM mutate status SIM rejected: reviewed source not ancestor
SIM mutate pr SIM rejected: owner decision missing or mismatched
SIM mutate source_commit SIM rejected: model review mismatch
SIM mutate head_sha SIM rejected: owner decision missing or mismatched
SIM mutate TASK_ID SIM rejected: owner decision missing or mismatched
SIM mutate findings SIM rejected: owner decision missing or mismatched
SIM mutate revision SIM rejected: model review mismatch
SIM mutate head_sha SIM rejected: B3 run mismatch
SIM mutate conclusion SIM rejected: B3 run mismatch
SIM mutate run_attempt SIM rejected: model review mismatch
SIM mutate sha SIM rejected: reviewed or canonical artifact differs from local evidence
SIM tasks.json unchanged; WATCH retained
T06 unrelated proof, no trust, self-review, read-only or mismatched reviewer, dismissed/stale/unbound approval, unmerged result, unprotected main, divergent merge and changed canonical artifact rejected; mock GitHub approval closes
T07 dependency and corrupt-record isolation
T08 stale local revision rejected
T09 read without NotebookLM (mock GitHub QA)
T10 tampered artifact causes PASS to reappear as blocker
WATCH invalid closure and deferral retained, bound future deferral suppressed, malformed-record isolation
```
