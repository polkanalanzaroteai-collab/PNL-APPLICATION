# B3 — kandydat naprawy · 19.12.2026
TASK_ID: PNL-APP-003 | STEP_ID: E0.1/B3 | STATUS: BLOCKED (kandydat, nie zamknięcie)
BASE_HEAD: 65ab282586516379e96c1d29270d999c4fc689c7
EXPECTED: odrzucenie obcych dowodów i samooceny, poprawny router, izolacja, nadzór i konkurencyjne zapisy; niezależny QA.
ACTUAL: na izolowanej kopii oryginału polecenie write z DATA.md jako dowodem i MAPS.md jako recenzją zwróciło RC=0, watch pusty. W kandydacie proof jest powiązany z zadaniem/rewizją/commit SHA, artefakty sprawdzane SHA256, zamknięcie wymaga podpisu zaufanego niezależnego QA. Router wybiera dokumenty oraz jeden rozdział ROADMAP. Watch nie wycisza uszkodzonego PASS; izoluje błędy zależności. Lokalne zapisy atomowe z fcntl i fsync.
EVIDENCE: python3 test_state.py, uruchomiony w izolowanym katalogu; poniższy log rzeczywisty. Testowy podpis syntetyczny służy wyłącznie regresji, nie jest odbiorem B3.
T01 current state aligned with assignment
T02 complete selective context, roadmap section only
T03 atomic local result, checkpoint and exclusive lock
T04 new process resumes
T05 unauthorized local writer denied; race one winner
T06 unrelated proof, no trust, self-review and forged signature rejected; fixture signed approval alone closes
T07 dependency and corrupt-record isolation
T08 stale local revision rejected
T09 offline read without NotebookLM
T10 tampered artifact causes PASS to reappear as blocker
WATCH invalid closure retained, future deferment suppressed, blockers distinct

Niezależna recenzja i zdalna próba konfliktu wymagają potwierdzenia. Rejestr produkcyjnych kluczy QA nie został skonfigurowany; nie zmieniano zabezpieczeń. Brak dowodu zewnętrznej tożsamości Work. Kandydat pozostaje poza main; E0 nieodebrane. B4 i zakres PWA bez zmian.

Niezależna sesja QA ChatGPT (nie Claude) uruchomiła testy i wykryła dwa dodatkowe przypadki: uszkodzony rekord typu lista przerywał watch, a niepowiązane odroczenie mogło wyciszyć przypomnienie. Wprowadzono regresje i poprawki: watch obsługuje rekord malformed bez zatrzymania pozostałych; DEFERRED wymaga powiązanego dowodu i zgodnej daty. Świeże wyniki:
T01 current state aligned with assignment
T02 complete selective context, roadmap section only
T03 atomic local result, checkpoint and exclusive lock
T04 new process resumes
T05 unauthorized local writer denied; race one winner
T06 unrelated proof, no trust, self-review and forged signature rejected; fixture signed approval alone closes
T07 dependency and corrupt-record isolation
T08 stale local revision rejected
T09 offline read without NotebookLM
T10 tampered artifact causes PASS to reappear as blocker
WATCH invalid closure and deferral retained, bound future deferral suppressed, malformed-record isolation
Drugi odczyt niezależnego QA potwierdził oba pierwotne przypadki i ujawnił rekord bez pola next. Dodano walidację kompletności rekordu i regresję.
T01 current state aligned with assignment
T02 complete selective context, roadmap section only
T03 atomic local result, checkpoint and exclusive lock
T04 new process resumes
T05 unauthorized local writer denied; race one winner
T06 unrelated proof, no trust, self-review and forged signature rejected; fixture signed approval alone closes
T07 dependency and corrupt-record isolation
T08 stale local revision rejected
T09 offline read without NotebookLM
T10 tampered artifact causes PASS to reappear as blocker
WATCH invalid closure and deferral retained, bound future deferral suppressed, malformed-record isolation
