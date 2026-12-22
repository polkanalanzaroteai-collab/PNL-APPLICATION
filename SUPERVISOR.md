# Nadzór nad stanem
Po każdym zapisie i wznowieniu Work uruchamia python3 state.py watch. Nadzorca dostaje tylko wynik polecenia. Porównuje TASK_ID i rev z poprzednim raportem. Raportuje tylko zmianę, blokadę i następny krok. PASS usuwa przypomnienie. Nie wysyła wiadomości. Brak harmonogramu.
Przed pracą agent otrzymuje wynik read dla swojej roli. BLOCKED pozwala tylko usuwać przyczynę. Wyniki poza main przekazuje Work wraz z bazowym SHA. Wyłącznie Work scala po porównaniu SHA i dowodów, bez force, przez push fast-forward z aktualnego main. Przy konflikcie pobiera stan ponownie i uzgadnia różnice. Nie ponawia niepewnego zapisu bez odczytu.
python3 state.py write TASK_ID Work REV STATUS ACTUAL DOWÓD NEXT [RECENZJA]
Dowody i recenzje jako osobne, nowe pliki w repo. Work sprawdza autorstwo QA i zgodność z wynikiem. Skrypt kontroluje integralność, nie tożsamość. Commit obejmuje dowody i tasks.json. Po push odczytać commit i porównać. Wycofywać przez revert po uzgodnieniu.
