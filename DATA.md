# DATA — Airtable i kontrakt danych
Audyt 17.12.2026 (odczyt, bez zmian): baza Aplikacja appP7v4byj9WrFeaP.
| tabela | rekordy | wynik |
|---|---:|---|
| days | 5 | 12,10,15,21,18 punktów |
| places | 76 | 76 unikalnych ID i slugów, 76 opisów <=450 wg długości JS, 76 linków wyszukiwania Google Maps; GPS/zdjęcia/audio/official_url/ticket_url 0; godziny 6, ceny 7, parking 2 |
| route_points | 76 | unikalne ID i pary day_id/order_in_day; brak osieroconych referencji, map_link 0 |
| tags | 18 | definicje |
| place_tags | 0 | brak przypisań |
| media | 0 | brak rekordów |
| links | 13 | URL 0 |
| app_filters | 7 | definicje, nie dowód działania |
| Table 9 | 0 | nie zmieniać |
Źródła: „Przewodnik. Lanzarote W Pięć Dni Dookoła Wyspy 2026.pdf” i warianty (1),(2); „Polka_na_Lanzarote_App_Database_Airtable_FlutterFlow.xlsx” README: 76 miejsc, 399 place_tags, 152 media, 13 links, import CSV bez weryfikacji PDF. Wcześniejsze informacje o paczce Firestore 746 dokumentów nie dowodzą importu. Dokumentacja marki deklaruje 111 miejsc; różnica 35 nie jest dowodem brakujących atrakcji. Ustal wersję kanoniczną i dopasowanie pozycja PDF/strona -> place_id -> match/missing/extra/duplicate/ambiguous. Nie odtwarzaj pustych placeholderów.
## Kontrakt proponowany, nie migracja
Zachowaj place_id/day_id/route_point_id; dodaj w staging source_page, source_version, verified_at, verification_status, gps_source, entrance/parking/trigger lat/lon, trigger_radius_m, audio_script_version, media_license, audio_duration, content_version. Oddziel lokalizacje miejsca, wejścia, parkingu i aktywacji. Brak != false. Ceny/godziny z datą i źródłem. Waliduj ID, referencje, duplikaty, kolejność, GPS na wyspie, URL i faktyczny cel, długość opisów, multimedia i prawa. HTTP 200 nie dowodzi poprawnego celu. Staging + QA + single writer; nie zmieniaj schematu ani rekordów bez autoryzacji. Snapshot przed zmianą; eksport wersjonowany JSON + media z manifestem, hash, rollback. Nie umieszczaj tokenu Airtable w aplikacji. Brak krytycznego pola blokuje publikację rekordu/pakietu. Raportuj opcjonalne braki osobno.
