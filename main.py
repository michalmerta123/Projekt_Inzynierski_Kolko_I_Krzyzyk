import random
from multiprocessing import Pool, cpu_count
import matplotlib.pyplot as plt
import numpy as np

from Zasady_gier import KlasyczneTTT, SekwencjaTTT, PieRuleTTT, OdwroconeTTT
from AI import get_minmax_move, get_mcts_move, get_random_move, get_almost_random_move

# --- CONFIG ---
WARIANT = OdwroconeTTT       # "KlasyczneTTT" / "SekwencjaTTT" / "PieRuleTTT" / "OdwroconeTTT"
ALGORYTM_X = "mcts"         # "minmax" lub "mcts"
ALGORYTM_O = "mcts"         # "minmax" lub "mcts"
ITERACJE_MCTS = 5000
TYP_RUCHU = "prawie_losowy"          # "losowy" lub "prawie_losowy"
WARTOSCI_P_X = [round(x, 2) for x in np.linspace(0, 1, 11)]
WARTOSCI_P_O = [round(x, 2) for x in np.linspace(0, 1, 11)]
LICZBA_GIER = 1000
PROCESY = max(1, cpu_count() - 1)
SEED = 19

cache = {}

 
def ruch_algorytmu(gra, algorytm):
    """ Wybiera następny ruch za pomocą wybranego algorytmu """
    if algorytm == "mcts":
        return get_mcts_move(gra, ITERACJE_MCTS)
    if algorytm == "minmax":
        return get_minmax_move(gra, cache)
    raise ValueError(f"Nieznany algorytm: {algorytm!r}")


def zagraj_partie(p_x, p_o):
    """ Rozgrywa jedną pełną partię od początku planszy do końca i zwraca informację kto wygrał """
    p = {'X': p_x, 'O': p_o}
    algorytmy = {'X': ALGORYTM_X, 'O': ALGORYTM_O}
    gra = WARIANT()

    while gra.sprawdz_wygrana() is None:
        gracz = gra.role[gra.aktualny_gracz]
        if random.random() < p[gracz]:
            move = ruch_algorytmu(gra, algorytmy[gracz])
        elif TYP_RUCHU == "prawie_losowy":
            move = get_almost_random_move(gra)
        else:
            move = get_random_move(gra)
        gra.wykonaj_ruch(move)

        if isinstance(gra, PieRuleTTT) and gra.czy_decyzja_o_zamianie(): #Dodatkowa analiza do PieRuleTTT. Losuje czy podjąć racjonalną decyzję, czy zalosować zamianę.
            if random.random() < p['O']:
                zamiana = gra.czy_oplaca_sie_zamienic()
            else:
                zamiana = random.choice([True, False])
            if zamiana:
                gra.zamien_role()
    wynik = gra.sprawdz_wygrana()
    return 'Draw' if wynik == 'Draw' else gra.role[wynik]


def graj_pare(para):
    """ Rozgrywa ustaloną liczbę gier dla jednej komórki heatmapy """
    p_x, p_o = para
    random.seed(f"{SEED}-{p_x}-{p_o}")
    wyniki = {'X': 0, 'O': 0, 'Draw': 0}
    for _ in range(LICZBA_GIER):
        wyniki[zagraj_partie(p_x, p_o)] += 1
    return wyniki


def rysuj_heatmape(wyniki):
    """ Funkcja rysująca heatmapę dla danych wyników oraz listująca przydatne wskaźniki """
    dane = np.array([np.log((w['X'] + 0.5) / (w['O'] + 0.5)) for w in wyniki])
    dane = dane.reshape(len(WARTOSCI_P_X), len(WARTOSCI_P_O))
    m = max(np.abs(dane).max(), 1)

    przekatna = np.diag(dane)
    asymetria = (dane + dane.T) / 2
    remisy_proc = np.mean([w['Draw'] / LICZBA_GIER for w in wyniki]) * 100

    print(f"\n--- METRYKI: {WARIANT.nazwa} ({ALGORYTM_X.upper()} vs {ALGORYTM_O.upper()}, {TYP_RUCHU}) ---")
    print(f"Średnia globalna (bias):      {np.mean(dane):.3f}")
    print(f"Niesprawiedliwość (MAE asym): {np.mean(np.abs(asymetria)):.3f}")
    print(f"Średnia na przekątnej:        {np.mean(przekatna):.3f}")
    print(f"MAE na przekątnej:            {np.mean(np.abs(przekatna)):.3f}")
    print(f"Średni odsetek remisów:       {remisy_proc:.1f}%\n")

    plt.figure(figsize=(9, 7))
    plt.imshow(dane, cmap="RdYlGn", vmin=-m, vmax=m, origin="lower")
    plt.colorbar()
    plt.xticks(range(len(WARTOSCI_P_O)), [f"{p:.1f}" for p in WARTOSCI_P_O])
    plt.yticks(range(len(WARTOSCI_P_X)), [f"{p:.1f}" for p in WARTOSCI_P_X])
    plt.xlabel("p dla O")
    plt.ylabel("p dla X")
    plt.title(f"{WARIANT.nazwa} | Logarytm szans X względem O ({ALGORYTM_X.upper()})")

    ax = plt.gca()
    for i in range(len(WARTOSCI_P_X)):
        for j in range(len(WARTOSCI_P_O)):
            w = wyniki[i * len(WARTOSCI_P_O) + j]
            waga = "bold" if i == j else "normal"
            kolor = "white" if abs(dane[i, j]) > 0.65 * m else "black"
            plt.text(j, i, f"{dane[i, j]:.1f}", ha="center", va="center", fontweight=waga, color=kolor)
            plt.text(j - 0.45, i + 0.44, f"{w['X']}", ha="left", va="top", color=kolor, fontsize=6.5, alpha=0.85)
            plt.text(j + 0.45, i + 0.44, f"{w['O']}", ha="right", va="top", color=kolor, fontsize=6.5, alpha=0.85)
            plt.text(j, i - 0.44, f"R:{w['Draw']}", ha="center", va="bottom", color=kolor, fontsize=6.5, alpha=0.85)
            if i == j:
                ramka = plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, edgecolor="black", linewidth=2)
                ax.add_patch(ramka)

    plt.tight_layout()
    nazwa_pliku = f"heatmapa_{WARIANT.nazwa}_{ALGORYTM_X}_{TYP_RUCHU}.png"
    plt.savefig(nazwa_pliku, dpi=200)
    plt.show()


def main():
    pary = [(px, po) for px in WARTOSCI_P_X for po in WARTOSCI_P_O]
    wyniki = []
    with Pool(PROCESY) as pool:
        for i, w in enumerate(pool.imap(graj_pare, pary), 1):
            wyniki.append(w)
            print(f"\rPostęp: {i}/{len(pary)}", end="")
    rysuj_heatmape(wyniki)


if __name__ == "__main__":
    main()