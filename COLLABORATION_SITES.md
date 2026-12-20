# Centrum Projektu Sites — kontrakt współpracy AI
Data: 2026-12-19 | TASK_ID: PNL-APP-003 | STEP_ID: E0.1/SITES-HANDOFF | STATUS: PLAN (nie odbiór E0)
Cel: rozwijać istniejące Centrum Projektu jako wspólny, selektywny interfejs pracy Work/Codex, Claude i Gemini. Bez budowy aplikacji turystycznej, zmiany jej zakresu lub tworzenia nowego panelu.

## Architektura i role
- GitHub main pozostaje jedynym kanonicznym stanem technicznym, zgodnie z AGENT_WORKFLOW.md. Sites jest interfejsem/dostępem w pierwszej kolejności; nie niezależnym źródłem prawdy. NotebookLM/Gemini wspiera analizę wiedzy; Airtable jest źródłem danych atrakcji.
- Niezależna rola koordynatora istnieje jako oddzielne zadanie harmonogramowe ChatGPT (autonomiczny dispatch niepotwierdzony). Work/Codex to wykonawcy, jeden writer. Gemini API działa doradczo i analizuje zatwierdzone publiczne fragmenty; Claude/Grok opcjonalne. QA nie może zatwierdzać własnej pracy. 
- Odczyt Sites: tylko aktualna rewizja, następne zadanie, zależności, blokady, decyzje i wskazane dowody. Nie ponawiać odczytu całej dokumentacji. Przy braku dostępu/starym stanie użyć selektywnego odczytu GitHub zgodnie z CONTEXT_INDEX.md.
- Aktualna publikacja Sites v1 posiada zdalny endpoint MCP i prywatną kontrolę dostępu. Odczyt przez aplikację ChatGPT zwrócił rewizję 1. Dostęp Claude i Gemini, zapis przez innych klientów i synchronizacja GitHub NIE zostały potwierdzone.
- Używać wyłącznie oficjalnie obsługiwanej autoryzacji OAuth i minimalnych uprawnień. Dokładny adres prywatnego MCP właściciel przekazuje osobiście, nie w publicznym repo. Nie upubliczniać Site, nie eksportować tokenów, cookies, danych kupujących ani e-booka.

## Historyczny plan opcjonalnej integracji (nie jest bieżącym zadaniem)
1. Zweryfikuj zgodność z AGENTS.md, AGENT_WORKFLOW.md, QUALITY.md, NEXT_TASK.md oraz niniejszym dokumentem. Nie zmieniaj NEXT ani bramek E0–E10.
2. Sprawdź kompatybilność klienta Claude/Claude Code z prywatnym Sites MCP (Streamable HTTP, OAuth, discovery i schema); dokumentuj rzeczywiste błędy. Zweryfikuj niezależny odczyt rewizji, zadania PNL-APP-003 i B3/B4. Powtórz dla Gemini w odrębnym kliencie, jeśli dostęp jest autoryzowany. Nie przedstawiaj symulowanego odczytu jako realnego.
3. Zaprojektuj jednokierunkową projekcję GitHub -> Sites z identyfikatorem commit SHA, rewizją, czasem odczytu i oznaczeniem stale/blocked. Zmiany agentów ze Sites trafiają najpierw do kolejki propozycji/staging, nie bezpośrednio do main. Codex sprawdza expected_revision, idempotency key, zakres i właściciela, a następnie zapisuje autoryzowany commit. Po odczycie docelowego commitu odświeża projekcję Sites. Nie deklaruj synchronizacji przed testem. Brak lub błąd synchronizacji blokuje zależne zapisy, nie niezależne zadania.
4. Wyznacz kontrakt operacji: odczyt stanu, pobranie koperty zadania, zgłoszenie wyniku z dowodem, niezależne QA i przekazanie następnego kroku. W istniejącym MCP dostępne są operacje odczytu i aktualizacji pojedynczego rekordu z oczekiwaną rewizją; ich schemat odkryć w kliencie, nie zgadywać nazw pól. To nie dowód autoryzacji na kanoniczny zapis GitHub.
5. Koperta: TASK_ID, STEP_ID, role, owner, expected_revision, source_commit_sha, required_context, expected, actual, evidence (powiązane z konkretnym zadaniem i wersją), status, reviewer, next, idempotency_key. Stare rewizje, powtórki, niepowiązane dowody i samoocena muszą być odrzucone. Trzymać tożsamość rzeczywistego wywołującego po stronie serwera, nie ufać dowolnemu polu actor.
6. Przygotuj QA: odczyt z trzech środowisk; powtórzone zgłoszenie bez duplikatu; konflikt dwóch rewizji; odrzucenie fałszywego dowodu i samooceny; brak synchronizacji nie ukrywa blokady; odczyt po zmianie HEAD; uprawnienia odczytu/zapisu i brak wycieku sekretów. Używać odizolowanego środowiska lub danych testowych, bez modyfikacji produkcyjnych rekordów na próbę. Odbiór B3 nadal wymaga istniejących T01–T10 i niezależnego QA.

## NotebookLM (opcjonalny, B4 CANCELLED zakresu)
- Gemini Notebook posiada oficjalny MCP: https://notebook.googleapis.com/mcp (Google Developers: https://developers.google.com/notebook/docs/mcp). Nie mylić go z odrębnym API Notebook Enterprise w Discovery Engine. Nie instalować pakietów społecznościowych i nie przełączać trybów na podstawie niezweryfikowanej hipotezy.
- B4: metadane i lista źródeł udokumentowane, odczyt treści ograniczony (early access), niezależny audyt niepotwierdzony. Nie ponawiać wcześniejszych testów bez potrzeby. Potwierdzić dokładny endpoint i źródło komunikatu; Google zaleca Issue Tracker (https://developers.google.com/notebook/docs). Nie blokować współpracy Sites oczekiwaniem na B4.
- NotebookLM jest kopią wiedzy, nie żywym stanem wykonawczym. Dołączać zatwierdzoną wersję niniejszego kontraktu i odnotować źródło, commit, datę. Nie zakładać automatycznej synchronizacji; źródła odświeżać po zatwierdzonych zmianach.

## Chain-of-State
TASK_ID: PNL-APP-003 | STEP_ID: E0.1/SITES-HANDOFF
EXPECTED: zweryfikowany punkt dostępu i pisemny plan dla Claude.
ACTUAL: ustalono istnienie prywatnej publikacji z MCP; odczyt ChatGPT potwierdzony; integracje pozostałych klientów i synchronizacja są nieprzetestowane.
EVIDENCE: metadane Sites v1, odczyt stanu rev. 1, GitHub NEXT_TASK.md/AGENT_WORKFLOW.md, log B4 z 18.12.2026.
STATUS: PLAN; E0/B3 nadal BLOCKED; nie oznaczać PASS ani nie wdrażać następnych etapów.

Aktualizacja 19.12.2026: Sites odczyt i zapis ChatGPT potwierdzone, synchronizacja automatyczna nadal niepotwierdzona. Nie wymagać MCP Gemini/Claude ani NotebookLM/Google OAuth. Zob. SUPERVISOR.md.
