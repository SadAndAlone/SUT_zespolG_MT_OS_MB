"""Składa raport PDF z zajęć projektowych nr 8 (blok P5)."""

from pathlib import Path

from fpdf import FPDF

KATALOG = Path(__file__).resolve().parent
WYKRES = KATALOG / "wykres_goel_okumoto.png"
PDF_PATH = KATALOG.parent / "raporty" / "raport_P8.pdf"
FONT = Path(r"C:\Windows\Fonts\arial.ttf")
FONT_B = Path(r"C:\Windows\Fonts\arialbd.ttf")
FONT_I = Path(r"C:\Windows\Fonts\ariali.ttf")


class Raport(FPDF):
    def footer(self):
        self.set_y(-14)
        self.set_font("Arial", size=9)
        self.set_text_color(80, 80, 80)
        self.cell(0, 8, str(self.page_no()), align="C")
        self.set_text_color(0, 0, 0)


def linia(pdf: Raport, tekst: str, wysokosc: float = 5.4) -> None:
    pdf.multi_cell(0, wysokosc, tekst, new_x="LMARGIN", new_y="NEXT", align="L")


def akapit(pdf: Raport, tekst: str, rozmiar: int = 11, po: float = 2.2) -> None:
    pdf.set_font("Arial", size=rozmiar)
    linia(pdf, tekst, 5.2)
    pdf.ln(po)


def naglowek(pdf: Raport, tekst: str) -> None:
    pdf.ln(1)
    pdf.set_font("Arial", "B", 13)
    linia(pdf, tekst, 7)
    pdf.ln(1)


def punkt(pdf: Raport, tekst: str) -> None:
    pdf.set_font("Arial", size=11)
    linia(pdf, "•  " + tekst, 5.2)
    pdf.ln(0.4)


def main() -> None:
    pdf = Raport(format="A4")
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(18, 16, 18)
    pdf.add_font("Arial", "", str(FONT))
    pdf.add_font("Arial", "B", str(FONT_B))
    pdf.add_font("Arial", "I", str(FONT_I))
    pdf.add_page()

    pdf.set_font("Arial", "B", 14)
    linia(pdf, "Niezawodność systemów informatycznych", 7)
    pdf.set_font("Arial", "B", 13)
    linia(pdf, "Raport numer 8 (P5)", 6.5)
    pdf.set_font("Arial", size=12)
    linia(pdf, "Modele wzrostu niezawodności i wzorce odporności", 6)
    pdf.ln(1)
    pdf.set_font("Arial", size=11)
    linia(pdf, "Trudov Mykhailo, Mykola Blavitskyi, Oleh Stasiuk")
    linia(pdf, "Zespół G")
    linia(pdf, "13 grudnia 2026")
    pdf.ln(2)

    naglowek(pdf, "Model Goel–Okumoto")
    akapit(
        pdf,
        "Model dopasowano do wspólnego zbioru usterki_historyczne.csv (32 usterki, "
        "czasy wykrycia od 1,23 h do 52,65 h), a nie do kilku usterek własnego SUT. "
        "Oczekiwana skumulowana liczba usterek to m(t) = N (1 − e^(−bt)). "
        "Parametry wyznaczono funkcją scipy.optimize.curve_fit, punkt startowy "
        "p0 = [50; 0,02], z ograniczeniem N nie mniejszym niż liczba już znalezionych usterek.",
    )
    punkt(pdf, "N = 48,4 (błąd standardowy 3,6) — szacowana łączna liczba usterek")
    punkt(pdf, "b = 0,0196 (błąd standardowy 0,0021) — tempo wykrywania")
    punkt(pdf, "znalezione dotychczas: 32")
    punkt(pdf, "pozostałe: 48,4 − 32 = 16,4 (około 34% całości)")
    punkt(pdf, "zgodność z danymi: R² = 0,987; m(52,65 h) = 31,1 przy 32 obserwacjach")
    pdf.ln(1)
    pdf.image(str(WYKRES), w=148)
    pdf.ln(2)
    akapit(
        pdf,
        "Krzywa leży na punktach pomiarowych i nadal rośnie. Poziom N = 48,4 jest wyraźnie "
        "powyżej ostatniej obserwacji, więc zbiór usterek nie jest jeszcze wyczerpany.",
        po=2,
    )

    naglowek(pdf, "Czy testować dalej, czy wydawać")
    akapit(
        pdf,
        "Na końcu zebranych danych intensywność wykrywania wynosi jeszcze około 0,34 usterki "
        "na godzinę (pochodna m′(t) = N b e^(−bt) w t = 52,65 h). Model osiąga 95% N dopiero "
        "około 153 h, czyli po mniej więcej trzykrotnie dłuższym teście niż dotychczas. "
        "Zostało szacunkowo 16 usterek, w tym — sądząc po historii zbioru — mogą być wśród "
        "nich usterki krytyczne i poważne. Na tej podstawie nie wydajemy wersji: testowanie "
        "nadal znajduje defekty w tempie, które uzasadnia kolejną sesję. Wydanie miałoby sens "
        "dopiero bliżej wypłaszczenia krzywej, gdy pozostała liczba i intensywność spadną "
        "do akceptowanego ryzyka.",
    )
    akapit(
        pdf,
        "Zastrzeżenie: Goel–Okumoto zakłada skończoną pulę usterek i stały współczynnik b oraz "
        "natychmiastowe usuwanie każdej znalezionej usterki. To dane historyczne wspólnego "
        "zbioru, nie pomiar naszego wariantu banku, więc N nie jest prognozą liczby błędów "
        "w zespol_G.py.",
    )

    naglowek(pdf, "Retry wokół przelewu zewnętrznego")
    akapit(
        pdf,
        "Metoda BankSystem.przelew_zewnetrzny zostaje w wersji naiwnej: jedna próba, bez "
        "zabezpieczenia. Wokół niej dodano przelew_z_ponawianiem (plik nsi_p8_odpornosc.py). "
        "Łapie wyłącznie ProcesorNiedostepny. Po nieudanej próbie czeka 2^(próba−1) sekund "
        "(1 s, potem 2 s) i powtarza wywołanie, najwyżej 3 razy. Inne wyjątki, na przykład "
        "ujemna kwota, nie są ponawiane i nie dochodzą do procesora.",
    )
    akapit(
        pdf,
        "Test z kontrolowanym ZewnetrznyProcesor i generatorem random.Random(ziarno):",
    )
    punkt(
        pdf,
        "p = 1, ziarno 1: trzy odmowy, odstępy 1 s i 2 s, saldo bez zmian, historia pusta. "
        "Naiwna metoda w tej samej sytuacji kończy się po pierwszym wywołaniu.",
    )
    punkt(
        pdf,
        "p = 0,5, ziarno 1: pierwsza próba pada, druga księguje przelew 25 "
        "(status zaksiegowano, REF000002), saldo 1000 → 975. Pieniądze schodzą raz, "
        "bo SUT obciąża konto dopiero po udanym wyslij_przelew.",
    )
    punkt(
        pdf,
        "Kwota −5 przy sprawnym procesorze: ValueError, licznik wywołań procesora = 0.",
    )
    pdf.ln(1.5)
    akapit(
        pdf,
        "Dodatkowo jest prosty circuit breaker (próg 2 kolejne porażki, otwarcie na 10 s). "
        "Po dwóch odmowach stan jest otwarty i kolejne wywołanie w ogóle nie idzie do procesora. "
        "Po upływie czasu jedna próba testowa, która się udaje, wraca do stanu zamkniętego.",
    )

    naglowek(pdf, "Wnioski")
    akapit(
        pdf,
        "Naiwna integracja zamienia każdą chwilową niedostępność procesora w błąd dla klienta, "
        "mimo że druga próba sekundę później często przechodzi. Retry z rosnącym odstępem "
        "pochłania takie przerwy i nie dubluje księgowania: nieudane próby nie zmieniają salda. "
        "Gdy procesor leży dłużej, samo ponawianie nie wystarcza — trzy próby i tak kończą się "
        "tym samym wyjątkiem, a szybkie powtórki tylko obciążają padającą usługę. Dlatego odstęp "
        "rośnie, a circuit breaker po serii porażek przestaje wołać procesor do czasu próby testowej.",
    )
    akapit(
        pdf,
        "Kod: zadania/nsi_p8_model.py, zadania/nsi_p8_odpornosc.py, "
        "zadania/wykres_goel_okumoto.png.",
        po=1,
    )
    akapit(
        pdf,
        "Repozytorium: https://github.com/SadAndAlone/SUT_zespolG_MT_OS_MB",
    )

    naglowek(pdf, "Pytania kontrolne")
    pdf.set_font("Arial", "B", 11)
    linia(pdf, "1. Co oznaczają parametry N i b w modelu Goel–Okumoto?")
    akapit(
        pdf,
        "N to szacowana łączna liczba usterek w systemie: gdy t dąży do nieskończoności, "
        "m(t) dąży do N. b to współczynnik tempa wykrywania. Im większe b, tym szybciej "
        "krzywa zbliża się do N.",
    )
    pdf.set_font("Arial", "B", 11)
    linia(pdf, "2. Dlaczego dopasowanie do zbyt małej liczby punktów jest zawodne?")
    akapit(
        pdf,
        "Dwa lub trzy punkty da się przeprowadzić prawie każdą krzywą: algorytm dopasuje się "
        "do szumu, a nie do trendu, i N oraz liczba pozostałych usterek będą przypadkowe. "
        "Dlatego używamy 32 obserwacji ze wspólnego pliku, a nie usterek znalezionych "
        "we własnym wariancie.",
    )
    pdf.set_font("Arial", "B", 11)
    linia(pdf, "3. Czym różni się retry od circuit breaker? Kiedy sam retry nie wystarczy?")
    akapit(
        pdf,
        "Retry powtarza nieudaną operację po przerwie. Circuit breaker po serii porażek "
        "w ogóle przestaje wołać usługę (stan otwarty), a po czasie wpuszcza jedną próbę "
        "testową (stan półotwarty). Sam retry nie wystarczy, gdy usługa jest niedostępna "
        "długo: każda próba czeka na błąd lub timeout i dodatkowo obciąża padający system.",
    )
    if pdf.get_y() > pdf.h - pdf.b_margin - 22:
        pdf.add_page()
    pdf.set_font("Arial", "B", 11)
    linia(pdf, "4. Dlaczego exponential backoff jest lepszy niż ponawianie natychmiast?")
    akapit(
        pdf,
        "Natychmiastowe próby zalewają niedziałającą usługę i często trafiają w tę samą awarię. "
        "Rosnący odstęp (1 s, 2 s, 4 s, …) daje czas na powrót procesora i zmniejsza obciążenie "
        "w trakcie awarii.",
        po=0,
    )

    PDF_PATH.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(PDF_PATH))
    print(f"zapisano {PDF_PATH}  stron: {pdf.page}")


if __name__ == "__main__":
    main()
