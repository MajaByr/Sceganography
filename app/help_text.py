"""Content of the Help window (Kivy markup)."""


def _title(text):
    return f"[size=20sp][b][color=1f6f4a]{text}[/color][/b][/size]"


_SECTIONS = {
    "Jak korzystać": (
        "1. Wybierz zakładkę z algorytmem.\n"
        "2. Wybierz obraz nośny z listy albo wczytaj własny przyciskiem [b]Z pliku[/b] "
        "(PNG, BMP, JPG, TIFF, GIF, WEBP).\n"
        "3. Wybierz jeden z 10 gotowych tekstów albo wpisz własny. W zakładce KSX-LSB wybierasz tajny obraz.\n"
        "4. W razie potrzeby zmień parametry i kliknij [b]Ukryj informację[/b]."
    ),
    "Wyniki": (
        "[b]Obraz surowy / z osadzoną informacją[/b] - porównanie przed i po.\n"
        "[b]PSNR[/b] - miara zniekształcenia obrazu nośnego w dB; im więcej, tym mniej widoczne zmiany "
        "(zwykle powyżej 40 dB są niezauważalne).\n"
        "[b]Dane potrzebne do odczytu[/b] - to, co odbiorca musi znać oprócz obrazu (klucz, próg, "
        "liczba bitów itp.). Numery kanałów: 1 = R, 2 = G, 3 = B.\n"
        "[b]Odczytany tekst / obraz[/b] - odczytany z obrazu z osadzoną informacją. Zielone pole oznacza "
        "zgodność z oryginałem, czerwone - różnicę.\n"
        "[b]Eksportuj[/b] - tworzy nowy katalog ze wszystkim, co potrzebne do odczytu."
    ),
    "Eksport i odczyt": (
        "Katalog eksportu zawiera:\n"
        "  [b]stego.png[/b] - obraz z osadzoną informacją,\n"
        "  [b]parameters.txt[/b] - nazwę algorytmu i wartości w postaci nazwa=wartość,\n"
        "  [b]channelN_overhead.txt[/b] / [b]channelN_skipped.txt[/b] - listy pozycji (Reversible, PVD).\n"
        "Przycisk [b]Odczytaj z eksportu[/b]: wejdź do katalogu eksportu i kliknij [b]Odczytaj ten katalog[/b]. "
        "Aplikacja sama przełączy się na właściwą zakładkę. Oryginalny tekst nie jest zapisywany, więc odczytu "
        "nie ma z czym porównać. Klucz jest zapisany jawnie - kto ma cały katalog, ten odczyta informację.\n"
        "Konwersja obrazu do JPG, skalowanie lub przycięcie niszczą ukrytą informację."
    ),
    "Powiększanie obrazów": (
        "Kółko myszy lub przyciski [b]+[/b] / [b]−[/b] - powiększanie. Przeciąganie - przesuwanie. "
        "Podwójne kliknięcie lub [b]Reset[/b] - widok początkowy."
    ),
    "Obrazy i kanały": (
        "W obrazie kolorowym tekst trafia najpierw do kanału R, a gdy się nie mieści - także do G i B "
        "(BPCS i KSX-LSB rozkładają dane po wszystkich kanałach według klucza). Obraz szary (również "
        "zapisany jako RGB z trzema równymi kanałami) ma jeden kanał, więc 3 razy mniejszą pojemność. "
        "Przezroczystość jest pomijana. Gdy informacja się nie mieści, pojawia się czerwony komunikat."
    ),
    "LSBMR": (
        "LSB Matching Revisited (Mielikainen, 2006). Para pikseli przenosi 2 bity: pierwszy to najmłodszy bit "
        "pierwszego piksela, drugi to zależność między obydwoma. Zmiany o ±1, średnio 0,375 na piksel. "
        "Kolejność par wyznacza [b]klucz[/b]. Pojemność: 1 bit na piksel w kanale."
    ),
    "Reversible": (
        "Reversible Data Hiding (Ni i in., 2006). Przesuwanie histogramu: bity trafiają do pikseli o "
        "najczęstszej wartości. Po odczycie odtwarzany jest dokładnie obraz oryginalny. Pojemność zależy od "
        "liczby pikseli w szczycie histogramu, więc bywa niewielka. Bez parametrów."
    ),
    "PVD": (
        "Pixel-Value Differencing + LSB (Wu i in., 2004). Im bardziej różnią się sąsiednie piksele, tym więcej "
        "bitów chowa się w parze. Duża pojemność, niższy PSNR. Bez parametrów."
    ),
    "BPCS": (
        "Bit-Plane Complexity Segmentation (Kawaguchi, Eason, 1998). Bloki 8x8 płaszczyzn bitowych "
        "przypominające szum zastępowane są danymi. [b]Klucz[/b] ustala kolejność bloków, [b]α0[/b] to "
        "minimalna złożoność bloku uznawanego za szum (niższy próg = większa pojemność, bardziej widoczne "
        "zmiany). Obrazy o gładkich obszarach (np. szachownica) nie mają miejsca na dane."
    ),
    "Edge-adaptive": (
        "Edge Adaptive LSBMR (Luo i in., 2010). LSBMR stosowany tylko do par pikseli na krawędziach "
        "(różnica co najmniej T). Próg [b]T[/b] dobierany jest automatycznie do długości tekstu."
    ),
    "KSX-LSB": (
        "Key-Scrambled XOR LSB - ukrywa [b]obraz w obrazie[/b]. Bity tajnego obrazu są mieszane według "
        "[b]klucza[/b], łączone XOR z maską i zapisywane w [b]k[/b] najmłodszych bitach nośnika. Zbyt duży "
        "tajny obraz jest automatycznie zmniejszany; większe k to ostrzejszy odzysk i bardziej "
        "zniekształcony nośnik."
    ),
}

HELP_TEXT = "\n\n".join(f"{_title(title)}\n{body}" for title, body in _SECTIONS.items())
