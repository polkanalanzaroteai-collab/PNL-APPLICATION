# CONTEXT_INDEX — kontrakt routera
Wczytuj po AGENTS.md i PROJECT_STATE.md tylko NEXT_TASK.md oraz wskazane pliki. To indeks Markdown; router w kandydacie B3 lokalnie przetestowany; wdrożenie na main nieodebrane.

| Zadanie | Dokumenty dodatkowe | Zakres źródeł |
|---|---|---|
| E0/E1 pamięć i wznowienie | MEMORY, QUALITY, ROADMAP | bieżące wersje i checkpoint |
| E2 role i integracje | AGENT_WORKFLOW, TOOLS, QUALITY | kontrakt konkretnej roli |
| E3 MAPS | MAPS, DATA, QUALITY | konkretne place_id i linki |
| E3 GEO | GEOFENCING, MAPS, QUALITY | zaakceptowane współrzędne próbki |
| E3 CONTENT/AUDIO | CONTENT_AUDIO, DATA, QUALITY | strony PDF przypisane do place_id |
| E3 DATA | DATA, AGENT_WORKFLOW, QUALITY | wyniki agentów i walidator |
| E4/E7 kod | ARCHITECTURE, odpowiedni moduł, QUALITY | diff i zależności |
| E5/E8 QA | QUALITY, ROADMAP, moduł testowany | build, log, wymagania |
| E6 skala | DATA, AGENT_WORKFLOW, moduł | partia zatwierdzonych miejsc |
| E9 wydanie | ARCHITECTURE, QUALITY, ROADMAP | release i dowody |
| E10 decyzja o wersji iOS/Android | ARCHITECTURE, ROADMAP (E10), QUALITY, TOOLS | wyniki E9, doświadczenia PWA, aktualne zasady sklepów, kosztorys i decyzja właściciela |

Nazwy w tabeli oznaczają pliki .md. Pamiętaj o zależnościach bezpośrednich, nie przechodź rekursywnie przez wszystkie odnośniki. Rozszerzenie kontekstu wymaga krótkiego powodu. Jeżeli indeks nie wystarcza, odczytaj wskazaną sekcję, nie cały dokument źródłowy. Zapisuj liczbę odczytanych plików/znaków, a tokeny tylko jeśli środowisko raportuje rzeczywisty pomiar. Nie podawaj fikcyjnych oszczędności.
