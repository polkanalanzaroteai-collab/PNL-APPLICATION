# Plan etapów E0–E9
Uzupełnienie V2.0 opracowane z START_CODEX_WORK.md, CONTEXT_INDEX.md, AGENTS.md i QUALITY.md. Etapy określają kolejność i warunki odbioru. Aktualne wykonanie rejestruje PROJECT_STATE.md.

## E0 – trwała pamięć
Zweryfikować prywatne repozytorium, komplet źródeł, wersje, dostęp i zgodność zapisów Work. Udokumentować ograniczenia integracji, istniejącego kodu, FlutterFlow, Firestore i kosztów. Bramką jest jednoznaczny, odczytany po zapisie checkpoint z dowodami. Notebook jest opcjonalny.
## E1 – selektywne wznowienie
Po E0 sprawdzić odczyt w nowej sesji, zgodność kontekstu z indeksem, zależności i listę odczytów. Wymagane Q10 oraz testy wznowienia bez Notebook.
## E2 – współpraca
Po E1 sprawdzić role, Single Writer, konflikty dwóch sesji, stare wersje, blokady, dowody i nadzór. Przed prototypem wymagane Q11 i niezależne potwierdzenie T01–T10.
## E3 – próbka trzech atrakcji
MAPS i CONTENT przygotowują próbkę. GEO zależy od MAPS, AUDIO od zatwierdzonego CONTENT. Po QA rola DATA scala wyniki według place_id. Wymagane źródła i prawa.
## E4 – prototyp
Po sprawdzeniu próbki wdrożyć minimalny przepływ mapy, nawigacji, opisu i audio z ręcznym dostępem. Udokumentować wybrany stack i działające buildy.
## E5 – ocena prototypu
Sprawdzić Q01–Q07 na właściwych urządzeniach, w tym GPS, tło, odmowę zgody, offline i przerwania. Niezależny QA ocenia dowody przed skalowaniem.
## E6 – przygotowanie danych do skalowania
Po odbiorze próbki zweryfikować pakiet jednego dnia, walidację, wersję i powrót do poprzedniego pakietu. Kolejne dni dopiero po sprawdzeniu pierwszego.
## E7 – MVP i pięć dni
Najpierw pełny dzień, potem rozszerzenie tą samą logiką po odbiorze dnia. Dla każdej partii powtórzyć kontrolę E6 i testy Q08.
## E8 – niezależna weryfikacja
Zweryfikować wymagania, regresje, dostępność, ochronę danych, prawa, koszty, baterię i wyniki Q01–Q12 w odpowiednim zakresie. Braki dowodów blokują zależne wydanie.
## E9 – wydanie
Sprawdzić docelowy build, wymagania sklepów i zgody. Przygotować rollback i monitoring. Publikacja wyłącznie po osobnej zgodzie właściciela.
