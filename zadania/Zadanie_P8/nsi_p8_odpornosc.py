"""
NSI – zajęcia projektowe nr 8 (P5): wzorce odporności wokół przelew_zewnetrzny.

SUT (zespol_G.przelew_zewnetrzny) zostaje w naiwnej wersji: jedna próba.
Retry i circuit breaker są na zewnątrz, tak jak w szkicu z instrukcji.
"""

from __future__ import annotations

import random
import sys
import time
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

_KORZEN = Path(__file__).resolve().parents[2]
_ZADANIA = Path(__file__).resolve().parents[1]
for _sciezka in (_ZADANIA, _KORZEN):
    if str(_sciezka) not in sys.path:
        sys.path.insert(0, str(_sciezka))

from zespol_G import BankSystem, ProcesorNiedostepny, ZewnetrznyProcesor

NUMER_ZEWN = "PL61109010140000071219812874"


def numer_konta(prefiks9: str) -> str:
    suma = sum(int(c) for c in prefiks9) % 10
    return prefiks9 + str(suma)


def przelew_z_ponawianiem(
    bank,
    numer_z,
    numer_docelowy,
    kwota,
    procesor=None,
    maks_prob=3,
):
    """Retry z exponential backoff. Przerwy: 1 s, 2 s, 4 s, ..."""
    for proba in range(1, maks_prob + 1):
        try:
            return bank.przelew_zewnetrzny(
                numer_z, numer_docelowy, kwota, procesor=procesor
            )
        except ProcesorNiedostepny:
            if proba == maks_prob:
                raise
            time.sleep(2 ** (proba - 1))


class CircuitOtwarty(Exception):
    """Wywołanie odrzucone, bo circuit breaker jest w stanie otwartym."""


class CircuitBreaker:
    """
    Zamknięty: wywołania idą do usługi.
    Otwarty: po serii porażek usługa nie jest wołana przez czas_otwarcia_s.
    Półotwarty: jedna próba testowa; sukces wraca do stanu zamkniętego.
    """

    def __init__(self, prog_niepowodzen=3, czas_otwarcia_s=30.0, zegar=None):
        self.prog_niepowodzen = prog_niepowodzen
        self.czas_otwarcia_s = czas_otwarcia_s
        self._zegar = zegar or time.monotonic
        self.kolejne_niepowodzenia = 0
        self.otwarty_do = 0.0
        self.stan = "zamkniety"

    def wywolaj(self, funkcja, *args, **kwargs):
        teraz = self._zegar()
        if self.stan == "otwarty":
            if teraz < self.otwarty_do:
                raise CircuitOtwarty(
                    "circuit breaker otwarty, procesor nie jest wolany"
                )
            self.stan = "polotwarty"
        try:
            wynik = funkcja(*args, **kwargs)
        except ProcesorNiedostepny:
            self.kolejne_niepowodzenia += 1
            if self.stan == "polotwarty" or self.kolejne_niepowodzenia >= self.prog_niepowodzen:
                self.stan = "otwarty"
                self.otwarty_do = self._zegar() + self.czas_otwarcia_s
                self.kolejne_niepowodzenia = 0
            raise
        self.stan = "zamkniety"
        self.kolejne_niepowodzenia = 0
        return wynik


def przelew_z_circuit_breaker(bank, breaker, numer_z, numer_docelowy, kwota, procesor):
    return breaker.wywolaj(
        bank.przelew_zewnetrzny,
        numer_z,
        numer_docelowy,
        kwota,
        procesor=procesor,
    )


def _bank(saldo=1000):
    bank = BankSystem()
    numer = numer_konta("123456789")
    bank.utworz_konto(numer, "Test", saldo)
    return bank, numer


def _ziarno_porazka_potem_sukces(p=0.5) -> int:
    """Ziarno, przy którym pierwsza próba pada, a druga się udaje."""
    for ziarno in range(10000):
        gen = random.Random(ziarno)
        pierwsza_pada = gen.random() < p
        druga_udaje = not (gen.random() < p)
        if pierwsza_pada and druga_udaje:
            return ziarno
    raise RuntimeError("brak ziarna dla zadanej sekwencji")


def test_retry_wyczerpanie():
    bank, numer = _bank()
    saldo_przed = bank.konta[numer].saldo
    proc = ZewnetrznyProcesor(prawdopodobienstwo_awarii=1.0, generator=random.Random(1))
    with patch.object(time, "sleep") as sen:
        try:
            przelew_z_ponawianiem(bank, numer, NUMER_ZEWN, 10, procesor=proc, maks_prob=3)
        except ProcesorNiedostepny:
            pass
        else:
            raise AssertionError("oczekiwano ProcesorNiedostepny po 3 probach")
        odstepy = [c.args[0] for c in sen.call_args_list]
    assert proc.licznik_wywolan == 3, proc.licznik_wywolan
    assert odstepy == [1, 2], odstepy
    assert bank.konta[numer].saldo == saldo_przed
    assert bank.konta[numer].historia == []
    print("PASS retry: 3 porazki, odstepy 1 s i 2 s, saldo bez zmian")


def test_retry_sukces_po_porazce():
    p = 0.5
    ziarno = _ziarno_porazka_potem_sukces(p)
    bank, numer = _bank()
    proc = ZewnetrznyProcesor(prawdopodobienstwo_awarii=p, generator=random.Random(ziarno))
    with patch.object(time, "sleep") as sen:
        wynik = przelew_z_ponawianiem(
            bank, numer, NUMER_ZEWN, Decimal("25"), procesor=proc, maks_prob=3
        )
    assert wynik["status"] == "zaksiegowano"
    assert proc.licznik_wywolan == 2
    assert [c.args[0] for c in sen.call_args_list] == [1]
    assert bank.konta[numer].saldo == Decimal("975")
    assert len(bank.konta[numer].historia) == 1
    print(
        f"PASS retry: ziarno {ziarno}, p={p}, "
        f"pierwsza proba pada, druga ksiegowana, ref={wynik['numer_referencyjny']}"
    )


def test_naiwna_wersja_nie_ponawia():
    bank, numer = _bank()
    proc = ZewnetrznyProcesor(prawdopodobienstwo_awarii=1.0, generator=random.Random(1))
    try:
        bank.przelew_zewnetrzny(numer, NUMER_ZEWN, 10, procesor=proc)
    except ProcesorNiedostepny:
        pass
    else:
        raise AssertionError("naiwna metoda powinna rzucic ProcesorNiedostepny")
    assert proc.licznik_wywolan == 1
    print("PASS porownanie: naiwny przelew_zewnetrzny konczy sie po 1 probie")


def test_retry_nie_lapie_innych_bledow():
    bank, numer = _bank()
    proc = ZewnetrznyProcesor(prawdopodobienstwo_awarii=0.0, generator=random.Random(1))
    try:
        przelew_z_ponawianiem(bank, numer, NUMER_ZEWN, -5, procesor=proc)
    except ValueError:
        pass
    else:
        raise AssertionError("ujemna kwota powinna rzucic ValueError")
    assert proc.licznik_wywolan == 0
    print("PASS retry: ValueError nie jest ponawiany i nie woła procesora")


def test_circuit_breaker():
    zegar = {"t": 0.0}

    def teraz():
        return zegar["t"]

    breaker = CircuitBreaker(prog_niepowodzen=2, czas_otwarcia_s=10.0, zegar=teraz)
    bank, numer = _bank()
    proc = ZewnetrznyProcesor(prawdopodobienstwo_awarii=1.0, generator=random.Random(7))

    for _ in range(2):
        try:
            przelew_z_circuit_breaker(bank, breaker, numer, NUMER_ZEWN, 10, proc)
        except ProcesorNiedostepny:
            pass
    assert breaker.stan == "otwarty"
    assert proc.licznik_wywolan == 2

    try:
        przelew_z_circuit_breaker(bank, breaker, numer, NUMER_ZEWN, 10, proc)
    except CircuitOtwarty:
        pass
    else:
        raise AssertionError("otwarty breaker powinien odrzucic wywolanie")
    assert proc.licznik_wywolan == 2

    zegar["t"] = 10.0
    proc_ok = ZewnetrznyProcesor(prawdopodobienstwo_awarii=0.0, generator=random.Random(1))
    wynik = przelew_z_circuit_breaker(bank, breaker, numer, NUMER_ZEWN, 10, proc_ok)
    assert wynik["status"] == "zaksiegowano"
    assert breaker.stan == "zamkniety"
    assert bank.konta[numer].saldo == Decimal("990")
    print(
        "PASS circuit breaker: po 2 porazkach stan otwarty, "
        "trzecie wywolanie nie idzie do procesora, po czasie proba testowa wraca do stanu zamknietego"
    )


def main() -> None:
    test_naiwna_wersja_nie_ponawia()
    test_retry_wyczerpanie()
    test_retry_sukces_po_porazce()
    test_retry_nie_lapie_innych_bledow()
    test_circuit_breaker()
    print("wszystkie testy odpornosci przeszly")


if __name__ == "__main__":
    main()
