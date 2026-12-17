# TOOLS — Skills, MCP i oszczędność kontekstu
Stan wcześniejszego audytu: Airtable MCP działał (9 tabel); GitHub MCP działał, lista repo konta marki pusta; Superpowers dostępne w poprzednim środowisku. Nie oznacza dostępności w każdej sesji Codex. Odkrywaj narzędzia przed użyciem; sprawdź uprawnienia, koszt, wersję i licencję. Nie instaluj wszystkiego.
## Skills
- https://github.com/obra/superpowers — writing-plans, systematic-debugging, test-driven-development, verification-before-completion, requesting-code-review, using-git-worktrees, subagent-driven-development. Użyj adekwatnie; przed deklaracją zakończenia obowiązkowa weryfikacja. Vercel/verification tylko dla rzeczywistego web/API, nie wymusza Vercel.
- https://github.com/flutter/agent-plugins i https://github.com/dart-lang/skills — kandydaci po potwierdzeniu stacku.
- https://github.com/expo/skills — alternatywny stack, nie instaluj równolegle bez potrzeby.
- https://github.com/mobile-dev-inc/Maestro — narzędzie testów mobilnych, nie tylko skill.
## MCP
Priorytet: GitHub (kod/diff), Google Drive (źródła), Airtable (wybrane pola), Context7 (dokumentacja), Dart/Flutter (po wyborze), Maestro (po buildzie), Firebase (tylko jeśli potrzebny). Gemini Notebook ma oficjalny MCP. Stan połączenia i ograniczenia opisuje INTEGRATION_STATUS.md. Google Maps: zweryfikowane API/źródła, koszty i licencje przed użyciem. TTS: tylko zatwierdzony dostawca. Figma opcjonalna; Vercel niepotrzebny bez uzasadnienia.
Linki do weryfikacji przed konfiguracją: https://github.com/github/github-mcp-server ; https://github.com/upstash/context7 ; https://pub.dev/packages/dart_mcp_server ; https://developers.google.com/maps/documentation/urls/get-started ; https://developer.android.com/develop/sensors-and-location/location/geofencing ; https://developer.apple.com/documentation/corelocation ; https://support.google.com/notebooklm/ .
## Tokeny
Odczyt przez indeks, tylko wymagane pola/strony/sekcje; deterministyczne skrypty walidacji zamiast LLM dla każdego rekordu; diff zamiast całego repo; wersjonowany cache; jeden agent na zadanie, QA na bramce. Mierz liczbę odczytów, znaki i rzeczywiste tokeny gdy dostępne; brak pomiaru nie uprawnia do procentowych oszczędności. Nie uruchamiaj kosztownych prób bez zgody.
