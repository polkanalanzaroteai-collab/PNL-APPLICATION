# Plan etapów E0–E10 · PWA V1 i przyszła adaptacja natywna
Aktualizacja zakresu 19.12.2026 po decyzji właściciela (ARCHITECTURE.md). Zachować kolejność, identyfikatory etapów, istniejące dowody, Single Writer, T01–T10, Q01–Q12 i statusy w PROJECT_STATE.md. Zmiana planu nie potwierdza wykonania etapów ani zamknięcia B3.

## E0 – trwała pamięć i gotowość projektowa
Zweryfikować prywatne repozytorium, komplet źródeł, wersje, dostęp i zgodność zapisów Work. Nie powtarzać wykonanych B1/B2/B4 w potwierdzonym zakresie. B3: naprawić kontrolę powiązanych dowodów, router, konflikty i nadzór; niezależne QA oraz testy T01–T10 zgodnie z NEXT_TASK.md. Odnotować PWA V1 i granice funkcji; udokumentować istniejące zasoby FlutterFlow/Firestore, Hostinger/HTTPS/backend, urządzenia i budżet bez zmian ani kosztów. Notebook opcjonalny. Bramka: odczytany checkpoint z dowodami i potwierdzona naprawa B3; nie budować aplikacji.
## E1 – selektywne wznowienie
Po E0 sprawdzić odczyt w nowej sesji, zgodność kontekstu z indeksem, zależności i listę odczytów, również odczyt nowej decyzji PWA bez Notebook. Wymagane Q10. Bramka: poprawne wznowienie bez ponawiania wykonanych zadań.
## E2 – współpraca i kontrakty
Po E1 sprawdzić role, Single Writer, konflikty dwóch sesji, stare wersje, blokady, dowody i nadzór. Zweryfikować dostępność OpenAI/Codex, Claude/Gemini jako kandydatów do council; nie pozorować niezależnego audytu i nie przekazywać prywatnych źródeł bez zgody. Ustalić kontrakt danych PL/EN i adapterów platformy, minimalne uprawnienia, QA i warunki akceptacji. Przed prototypem wymagane Q11 i niezależne potwierdzenie T01–T10.
## E3 – próbka trzech atrakcji
MAPS i CONTENT przygotowują próbkę ze zweryfikowanymi współrzędnymi atrakcji/wejścia/parkingu, odcinkiem pieszym, trybem jazdy i źródłami. GEO zależy od MAPS, AUDIO od zatwierdzonego CONTENT (PL/EN, prawa, rzeczywiste pliki). DATA po QA scala po place_id, sprawdza istniejący schemat Airtable (bez duplikatów) i waliduje wersjonowany pakiet z manifestem. Bramka: kompletna próbka, prawidłowe cele i licencje.
## E4 – prototyp PWA
Po E3 wdrożyć minimalny PWA: instalacja/HTTPS, mapa, wcześniej przygotowana trasa piesza i pozycja GPS, opisy/audio PL/EN, ręczny fallback, aktywny geofence, powrót z Google Maps, mikser/segmenty trasy, parking dla driving i wejście/atrakcja dla walking, lokalny stan i cache, testowe kody aktywacyjne. Sprawdzić dostęp do mapy offline z licencją oraz kompletność pakietu; zdefiniować interfejsy adapterów do późniejszego Capacitor bez budowy natywnej. Udokumentować stack, build i ograniczenia.
## E5 – ocena prototypu
Q01–Q07 na fizycznych iPhone i Android: instalacja w Safari/Chrome, mapa i pieszy odcinek, GPS foreground, odmowa lokalizacji, niedokładność, audio opt-in/kolizje/cooldown, ręczny fallback, powrót z Google Maps, lock/tło/force quit jako scenariusze ograniczeń i wznowienia (bez gwarancji pracy w tle), tryb samolotowy, ponowne pobranie po utracie cache, poprawny podział linków i testowa autoryzacja. QA niezależnie ocenia dowody, brak fałszywych aktywacji i testy bezpieczeństwa. Bramka: ostateczna decyzja PWA albo wariant rezerwowy (Flutter). Nie skalować bez odbioru.
## E6 – przygotowanie danych do skalowania
Po E5 potwierdzić kanoniczny PDF i uzgodnić 111 vs 76 bez założenia brakujących miejsc; mapować istniejące pola, zachować klucze i audyt. Przygotować jeden dzień PL/EN: zweryfikowane GPS, parkingi/ścieżki, treści, media, prawa, aktualizacje overrides, kompletność pakietu, wersję, rozmiar i rollback. Kolejne dni dopiero po sprawdzeniu pierwszego. Bez nieautoryzowanych zapisów do Airtable.
## E7 – MVP i pięć dni
Najpierw pełny dzień PWA i odbiór scenariusza klienta (zakup/aktywacja/pobranie, planowanie na postoju, Google Maps/CarPlay jako narzędzie pomocnicze, powrót do PWA i piesze zwiedzanie). Dokończyć lekki backend: Naffy/Stripe po weryfikacji możliwości, testowa/ręczna aktywacja gdy integracja automatyczna niepotwierdzona, bezpieczeństwo kodów i obsługa zwrotu. Odbiór docelowej metody dostępu wymagany przed wydaniem. Dopiero potem rozszerzenie tą samą logiką do pięciu dni; powtórzyć E6 i Q08 dla każdej partii.
## E8 – niezależna weryfikacja
Zweryfikować regresje, dostępność, ochronę danych, prawa, koszty, baterię, autoryzację, kompletność offline, poprawność informacji o ograniczeniach, Q01–Q12 na właściwych urządzeniach. Testy pieszo/na postoju lub z pasażerem. Odbiór niezależny; braki dowodów blokują zależne wydanie.
## E9 – wydanie PWA
Sprawdzić docelowy build, subdomenę/HTTPS, instalację iOS/Android, dostęp kupujących, rollback, aktualizacje i monitoring. Opublikować tylko po osobnej zgodzie właściciela. Bez App Store/Google Play w V1; przyszła adaptacja Capacitor lub Flutter wymaga odrębnego projektu, testów, zgodności zasad sklepów i zgody.

## E10 – decyzja o docelowej wersji iOS/Android (po wydaniu PWA)
TASK_ID: PNL-E10-001 | STEP_ID: E10.1 | STATUS: NOT_RUN (planowana bramka, nie bieżące zadanie).
Zależność: E9 odebrany i PWA faktycznie wydana; dowody z praktycznego użytkowania wystarczające do oceny. Nie rozpoczynać E10 przed E9 ani nie powtarzać wykonanych etapów.
EXPECTED: przygotować zwięzły raport decyzyjny i zadać właścicielowi pytanie: „Czy po doświadczeniach z PWA zatwierdzasz rozpoczęcie adaptacji do docelowych aplikacji na iOS (App Store) i Android (Google Play)?”.
Zakres raportu:
- Użyteczność PWA, opinie klientów, ograniczenia terenowe (GPS, audio w tle, offline, integracja z nawigacją), dane o użyciu tylko dostępne i zgodne z prywatnością; odróżnić pomiary od założeń.
- Porównać adaptację za pomocą Capacitor (hybrydowy runtime, ponowne użycie istniejącego kodu web) z implementacją natywną/wieloplatformową (np. Flutter); wybrać na podstawie PoC/analizy i kosztorysu, nie zakładać automatycznej akceptacji sklepów.
- Ocenić ponowne użycie wspólnych modułów, danych Airtable/JSON/media, UI PL/EN i backendu; zachować place_id, uprawnienia kupujących i postęp (z mechanizmem migracji, jeśli potrzebny). Zdefiniować niezbędne natywne adaptery GPS/geofencing, audio, storage/offline, deep links, uprawnienia i aktualizacje; bez obietnic niezawodnej pracy w tle/po force quit bez testów.
- Sprawdzić obowiązujące wtedy wymagania i koszty Apple/Google, zasady płatności i dostępu nabywców Naffy/Stripe, prywatność, podpisywanie, konta deweloperskie, dostępność, licencje oraz wymagane urządzenia i niezależny QA.
- Zaproponować zakres, harmonogram, budżet, ryzyka, testy na fizycznych iPhone i Android oraz plan utrzymania PWA i rollback. Nie generować kosztów, nie zakładać kont, nie publikować i nie implementować w E10.1 bez zgody.
ACTUAL: brak wykonania; E9 nieodebrany w momencie definiowania planu.
EVIDENCE: raport z danymi i źródłami, wyniki ewentualnego osobno zatwierdzonego PoC, kosztorys i jawna decyzja właściciela zapisana w GitHub.
Bramka decyzji: GO (zatwierdzenie zakresu i budżetu; dopiero następnie zaplanować wdrożenie i testy natywne), DEFERRED (odroczenie z warunkiem i terminem ponownej oceny), NO-GO (pozostać przy PWA). Brak decyzji = BLOCKED dla adaptacji. Po GO nadal wymagane osobne zatwierdzenie wydania sklepowego. Nie zastępuj E9 ani nie uznawaj decyzji za wdrożenie.

## Obsługa etapów przez Tasks
E0 wymaga odrębnego dowodu pełnego cyklu, niezależnej kontroli środowiska oraz odbioru B3. E1–E9 dziel na paczki w ramach otwartego etapu po spełnieniu wcześniejszych bramek. E10 pozostaje decyzją właściciela po E9. [Podział pracy](AGENT_WORKFLOW.md).
