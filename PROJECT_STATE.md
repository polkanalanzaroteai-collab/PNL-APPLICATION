# PROJECT_STATE — stan początkowy
Wersja 2.0 | 2026-12-17 | PNL-APP-002
PHASE: E0 | STATUS: NOT_RUN (wdrożenie nowej architektury)
Ostatni potwierdzony audyt: 17.12.2026, Airtable odczyt 9 tabel. Szczegóły w DATA.md. Brak zmian w bazie.

## Decyzje i ograniczenia
- NotebookLM: proponowana pamięć merytoryczna etapów, nie baza runtime; GitHub/Drive jako trwałe źródła wykonawcze; Airtable jako źródło edycji atrakcji. Router selektywnego kontekstu przed kodowaniem.
- Równoległe przygotowanie danych przez role MAPS, GEO, CONTENT, AUDIO; DATA scala po QA. Nie uruchomiono agentów.
- Flutter/FlutterFlow kierunek do sprawdzenia, nie zatwierdzony stack. Firestore, kod, urządzenia, konta dystrybucji i budżet niepotwierdzone. GitHub konta marki: pusta lista dostępnych repozytoriów podczas audytu; nie dowód braku kodu gdzie indziej.
- Pełny PDF i XLSX odnaleziono, odczytano fragmenty; nie uzgodniono 111 deklarowanych miejsc z 76 rekordami.
- NotebookLM, router, trwałe repozytorium i synchronizacja: NOT_RUN. Brak potwierdzonego bezpośredniego oficjalnego MCP NotebookLM konsumenckiego.

## Punkt kontrolny
TASK_ID: PNL-E0-001
STEP_ID: E0.1
EXPECTED: trwała lokalizacja dokumentacji i spis źródeł
ACTUAL: lokalny zestaw instrukcji przygotowany; brak potwierdzenia zapisu w docelowym repo/Drive
EVIDENCE: DATA.md (wyniki wcześniejszego audytu); ten zestaw plików
STATUS: NOT_RUN dla wdrożenia pamięci
NEXT: NEXT_TASK.md
HEAD / snapshot / test log: nieustalone
