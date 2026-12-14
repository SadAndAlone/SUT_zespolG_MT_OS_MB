"""
NSI – zajęcia projektowe nr 8 (P5): model wzrostu niezawodności Goel-Okumoto.

Dopasowanie do wspólnego zbioru usterki_historyczne.csv (nie do usterek własnego SUT).
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

KATALOG = Path(__file__).resolve().parent
CSV_PATH = KATALOG / "usterki_historyczne.csv"
if not CSV_PATH.exists():
    CSV_PATH = KATALOG.parent / "usterki_historyczne.csv"
WYKRES_PATH = KATALOG / "wykres_goel_okumoto.png"


def model_goel_okumoto(t, N, b):
    """Oczekiwana skumulowana liczba usterek do czasu t: m(t) = N (1 - e^{-bt})."""
    return N * (1.0 - np.exp(-b * t))


def wczytaj_czasy(sciezka: Path = CSV_PATH) -> list[float]:
    czasy = []
    with sciezka.open(encoding="utf-8") as f:
        for wiersz in csv.DictReader(f):
            czasy.append(float(wiersz["czas_wykrycia_h"]))
    czasy.sort()
    return czasy


def dopasuj(czasy: list[float]):
    t_dane = np.array(czasy, dtype=float)
    m_dane = np.arange(1, len(czasy) + 1, dtype=float)
    # N nie może być mniejsze niż liczba już znalezionych usterek, b > 0.
    parametry, kowariancja = curve_fit(
        model_goel_okumoto,
        t_dane,
        m_dane,
        p0=[max(50.0, len(czasy) * 1.5), 0.02],
        bounds=([len(czasy), 1e-6], [np.inf, np.inf]),
    )
    return t_dane, m_dane, parametry, kowariancja


def rysuj(t_dane, m_dane, N_est, b_est, sciezka: Path = WYKRES_PATH) -> None:
    t_krzywa = np.linspace(0.0, max(t_dane) * 1.35, 400)
    m_krzywa = model_goel_okumoto(t_krzywa, N_est, b_est)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.scatter(t_dane, m_dane, s=28, zorder=3, label="usterki zaobserwowane")
    ax.plot(
        t_krzywa,
        m_krzywa,
        color="C1",
        label=f"Goel-Okumoto  N={N_est:.1f}, b={b_est:.4f}",
    )
    ax.axhline(N_est, color="0.45", linestyle="--", linewidth=1, label=f"N = {N_est:.1f}")
    ax.set_xlabel("czas wykrycia [h]")
    ax.set_ylabel("skumulowana liczba usterek")
    ax.set_title("Model wzrostu niezawodności Goel-Okumoto")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(sciezka, dpi=150)
    plt.close(fig)


def main() -> None:
    czasy = wczytaj_czasy()
    t_dane, m_dane, parametry, kowariancja = dopasuj(czasy)
    N_est, b_est = (float(x) for x in parametry)
    znalezione = len(czasy)
    pozostale = N_est - znalezione
    m_koniec = float(model_goel_okumoto(t_dane[-1], N_est, b_est))
    # Intensywność wykrywania w chwili ostatniej usterki: m'(t) = N b e^{-bt}.
    intensywnosc = N_est * b_est * np.exp(-b_est * t_dane[-1])
    # Czas, w którym model osiąga 95% N.
    t_95 = float(-np.log(0.05) / b_est)
    ss_res = float(np.sum((m_dane - model_goel_okumoto(t_dane, N_est, b_est)) ** 2))
    ss_tot = float(np.sum((m_dane - np.mean(m_dane)) ** 2))
    r2 = 1.0 - ss_res / ss_tot
    blad_N = float(np.sqrt(kowariancja[0, 0]))
    blad_b = float(np.sqrt(kowariancja[1, 1]))

    print(f"plik: {CSV_PATH.name}")
    print(f"Oszacowane N = {N_est:.1f} (se {blad_N:.1f}), b = {b_est:.4f} (se {blad_b:.4f})")
    print(f"Usterki znalezione dotychczas: {znalezione}")
    print(f"Szacowana liczba pozostalych: {pozostale:.1f}")
    print(f"m(t_ostatnie={t_dane[-1]:.2f} h) = {m_koniec:.1f}")
    print(f"R^2 = {r2:.3f}")
    print(f"intensywnosc na koncu testow: {intensywnosc:.3f} usterki/h")
    print(f"czas do 95% N: {t_95:.1f} h (ostatnia obserwacja: {t_dane[-1]:.2f} h)")
    rysuj(t_dane, m_dane, N_est, b_est)
    print(f"zapisano {WYKRES_PATH.name}")


if __name__ == "__main__":
    main()
