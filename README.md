# SUT_zespolG_MT_OS_MB

Niezawodność systemów informatycznych, zespół G.
Trudov Mykhailo, Mykola Blavitskyi, Oleh Stasiuk.

System Under Test to system zarządzania kontem bankowym w pliku `zespol_G.py`.
Kod produkcyjny nie był poprawiany w trakcie semestru: testy dokumentują zachowanie,
w tym znane usterki z zajęć nr 1.

## Uruchomienie testów

```powershell
py -m pip install -r requirements-dev.txt
py -m pytest tests -v --cov=zespol_G --cov-report=term-missing --cov-branch
py test_nonfunctional_p5.py
```

Skrypt `test_nonfunctional_p5.py` kończy się kodem 1, bo wpłata zapisuje historię dwa razy.
To znana usterka, nie błąd uruchomienia. Pipeline w `.github/workflows/testy.yml`
nie maskuje tego kodu.

Model z zajęć nr 8 i test odporności:

```powershell
py zadania\Zadanie_P8\nsi_p8_model.py
py zadania\Zadanie_P8\nsi_p8_odpornosc.py
```

Skrypt modelu czyta `zadania/usterki_historyczne.csv` i zapisuje wykres obok siebie.

## Co jest w repozytorium

- `zespol_G.py` — SUT (ta sama kopia w `zadania/zespol_G.py`)
- `zadania/NSI_P1.py`, `zadania/awarie.jsonl` — baseline z zajęć nr 1
- `tests/` — testy strukturalne (zajęcia 2–3), funkcjonalne (zajęcia 4) i niefunkcjonalne
- `test_nonfunctional_p5.py` — obciążenie i współbieżność (zajęcia nr 5)
- `.github/workflows/testy.yml` — CI (zajęcia nr 7)
- `zadania/Zadanie_P8/` — model Goel–Okumoto, retry i circuit breaker (zajęcia nr 8)
- `raporty/` — raporty cząstkowe i sprawozdanie końcowe
