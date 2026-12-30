"""Content of the Help window (Kivy markup)."""


def _title(text):
    return f"[size=20sp][b][color=1f6f4a]{text}[/color][/b][/size]"


_SECTIONS = {
    "Sposób korzystania": (
        "1. Należy wybrać zakładkę z algorytmem.\n"
        "2. Obraz nośny można wybrać z listy lub wczytać z pliku przyciskiem [b]Z pliku[/b] "
        "(obsługiwane formaty: PNG, BMP, JPG, TIFF, GIF, WEBP).\n"
        "3. Dostępnych jest 10 gotowych tekstów; istnieje również możliwość wpisania własnego. "
        "W zakładce KSX-LSB istnieje możliwość wyboru tajnego obrazu.\n"
        "4. W razie potrzeby należy zmienić parametry, a następnie użyć przycisku [b]Ukryj informację[/b]."
    ),
    "Wyniki": (
        "[b]Obraz wejściowy / z osadzoną informacją[/b] - porównanie obrazu przed osadzeniem i po nim.\n"
        "[b]PSNR[/b] - miara zniekształcenia obrazu nośnego wyrażona w dB. Wyższa wartość oznacza mniej "
        "widoczne zmiany (zmiany przy wartościach powyżej 40 dB są zwykle niezauważalne).\n"
        "[b]Dane potrzebne do odczytu[/b] - informacje, które poza obrazem muszą być znane odbiorcy "
        "(klucz, próg, liczba bitów itp.). Numeracja kanałów: 1 = R, 2 = G, 3 = B.\n"
        "[b]Odczytany tekst / obraz[/b] - informacja odczytana z obrazu z osadzoną informacją. Zielone pole "
        "oznacza zgodność z oryginałem, czerwone - różnicę.\n"
        "[b]Eksportuj[/b] - tworzy nowy katalog zawierający wszystkie dane niezbędne do odczytu."
    ),
    "Eksport i odczyt": (
        "Katalog eksportu zawiera:\n"
        "  [b]stego.png[/b] - obraz z osadzoną informacją,\n"
        "  [b]parameters.txt[/b] - nazwę algorytmu oraz wartości zapisane w postaci nazwa=wartość,\n"
        "  [b]channelN_overhead.txt[/b] / [b]channelN_skipped.txt[/b] - listy pozycji (Reversible, PVD).\n"
        "W celu odczytu należy użyć przycisku [b]Odczytaj z eksportu[/b], przejść do katalogu eksportu "
        "i wybrać [b]Odczytaj ten katalog[/b]. Aplikacja automatycznie przełącza się na właściwą zakładkę. "
        "Oryginalny tekst nie jest zapisywany, dlatego porównanie z odczytem nie jest możliwe. Klucz jest "
        "zapisywany jawnie - każda osoba posiadająca cały katalog może odczytać informację.\n"
        "Konwersja obrazu do formatu JPG, skalowanie lub przycięcie powodują zniszczenie ukrytej informacji."
    ),
    "Powiększanie obrazów": (
        "Powiększanie: kółko myszy lub przyciski [b]+[/b] / [b]−[/b]. Przesuwanie: przeciąganie obrazu. "
        "Przywrócenie widoku początkowego: podwójne kliknięcie lub przycisk [b]Reset[/b]."
    ),
    "Obrazy i kanały": (
        "W obrazie kolorowym tekst zapisywany jest najpierw w kanale R, a jeżeli się w nim nie mieści - "
        "również w kanałach G i B (BPCS i KSX-LSB rozkładają dane po wszystkich kanałach zgodnie z kluczem). "
        "Obraz w skali szarości (także zapisany jako RGB z trzema identycznymi kanałami) ma jeden kanał, "
        "a więc trzykrotnie mniejszą pojemność. Przezroczystość jest pomijana. Jeżeli informacja się nie "
        "mieści, wyświetlany jest czerwony komunikat."
    ),
    "LSBMR": (
        "LSB Matching Revisited (Mielikainen, 2006). Para pikseli przenosi 2 bity: pierwszym jest najmłodszy "
        "bit pierwszego piksela, drugim - zależność między oboma pikselami. Wartości zmieniane są o ±1, "
        "średnio 0,375 zmiany na piksel. Kolejność par wyznacza [b]klucz[/b]. Pojemność: 1 bit na piksel "
        "w kanale."
    ),
    "Reversible": (
        "Reversible Data Hiding (Ni i in., 2006). Metoda przesuwania histogramu: bity zapisywane są "
        "w pikselach o najczęściej występującej wartości. Po odczycie dokładnie odtwarzany jest obraz "
        "wejściowy. Pojemność zależy od liczby pikseli w szczycie histogramu, dlatego bywa niewielka. "
        "Metoda nie ma parametrów."
    ),
    "PVD": (
        "Pixel-Value Differencing + LSB (Wu i in., 2004). Im większa różnica między sąsiednimi pikselami, "
        "tym więcej bitów można ukryć w parze. Metoda cechuje się dużą pojemnością i niższym PSNR. "
        "Nie ma parametrów."
    ),
    "BPCS": (
        "Bit-Plane Complexity Segmentation (Kawaguchi, Eason, 1998). Bloki 8x8 płaszczyzn bitowych "
        "przypominające szum są zastępowane danymi. [b]Klucz[/b] ustala kolejność bloków, natomiast "
        "[b]α0[/b] określa minimalną złożoność bloku uznawanego za szum (niższy próg oznacza większą "
        "pojemność i bardziej widoczne zmiany). Obrazy o gładkich obszarach (np. szachownica) nie zawierają "
        "miejsca na dane."
    ),
    "Edge-adaptive": (
        "Edge Adaptive LSBMR (Luo i in., 2010). Metoda LSBMR stosowana wyłącznie do par pikseli leżących "
        "na krawędziach (o różnicy co najmniej T). Próg [b]T[/b] jest dobierany automatycznie do długości "
        "tekstu."
    ),
    "KSX-LSB": (
        "Key-Scrambled XOR LSB - metoda ukrywania [b]obrazu w obrazie[/b]. Bity tajnego obrazu są mieszane "
        "zgodnie z [b]kluczem[/b], łączone operacją XOR z maską i zapisywane w [b]k[/b] najmłodszych bitach "
        "nośnika. Zbyt duży tajny obraz jest automatycznie zmniejszany. Większa wartość k oznacza "
        "ostrzejszy odzyskany obraz i większe zniekształcenie nośnika."
    ),
}

HELP_TEXT = "\n\n".join(f"{_title(title)}\n{body}" for title, body in _SECTIONS.items())
