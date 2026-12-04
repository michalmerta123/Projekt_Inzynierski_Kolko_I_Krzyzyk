import itertools
import random
from multiprocessing import Pool
import numpy as np

import main_v2
from Zasady_gier_v2 import ParzystaSumaTTT, WINNING_LINES

# --- CONFIG SKANU ---
WARTOSCI_P_ETAP1 = [0, 0.25, 0.5, 0.75, 1]  
GIER_ETAP1 = 10
ILE_DO_ETAPU2 = 10
WARTOSCI_P_ETAP2 = [round(x, 2) for x in np.linspace(0, 1, 11)]
GIER_ETAP2 = 30


def parzystosci_linii(liczby):
    return tuple(sum(liczby[i] for i in linia) % 2 for linia in WINNING_LINES)


def symetrie_planszy():
    def obrot(g): return [g[6], g[3], g[0], g[7], g[4], g[1], g[8], g[5], g[2]]
    def odbicie(g): return [g[2], g[1], g[0], g[5], g[4], g[3], g[8], g[7], g[6]]
    wynik = []
    g = list(range(9))
    for _ in range(4):
        wynik.append(g)
        wynik.append(odbicie(g))
        g = obrot(g)
    return wynik


def rozne_ustawienia():
    #redukujemy 2^9 = 512 ustawień poprzez symetrie i parzystość linii
    symetrie = symetrie_planszy()
    grupy = {}
    for liczby in itertools.product([0, 1], repeat=9):
        klucz = min(parzystosci_linii([liczby[s[i]] for i in range(9)]) for s in symetrie)
        if klucz not in grupy or (sum(liczby), liczby) < (sum(grupy[klucz]), grupy[klucz]):
            grupy[klucz] = liczby
    return sorted(grupy.values())


def graj_komorke(zadanie):
    liczby, p_x, p_o, liczba_gier = zadanie
    random.seed(f"{main_v2.SEED}-{liczby}-{p_x}-{p_o}")
    wyniki = {'X': 0, 'O': 0, 'Draw': 0}
    for _ in range(liczba_gier):
        wyniki[main_v2.zagraj_partie(p_x, p_o, ParzystaSumaTTT, {"liczby": liczby})] += 1
    return wyniki


def ocen(ustawienia, wartosci_p, liczba_gier):
    n = len(wartosci_p)
    zadania = [(liczby, px, po, liczba_gier)
               for liczby in ustawienia for px in wartosci_p for po in wartosci_p]
    wyniki = []
    with Pool(main_v2.PROCESY) as pool:
        for i, w in enumerate(pool.imap(graj_komorke, zadania), 1):
            wyniki.append(w)
            print(f"\rPostęp: {i}/{len(zadania)}", end="")
    print()

    oceny = []
    for k, liczby in enumerate(ustawienia):
        w = wyniki[k * n * n:(k + 1) * n * n]
        dane = np.array([np.log((x['X'] + 0.5) / (x['O'] + 0.5)) for x in w]).reshape(n, n)
        mae_przekatna = np.mean(np.abs(np.diag(dane)))
        mae_asymetria = np.mean(np.abs((dane + dane.T) / 2))
        remisy = np.mean([x['Draw'] / liczba_gier for x in w]) * 100
        oceny.append({"liczby": liczby,
                      "mae_przekatna": mae_przekatna,
                      "mae_asymetria": mae_asymetria,
                      "wynik": mae_przekatna + mae_asymetria,
                      "remisy": remisy
                    })
    return sorted(oceny, key=lambda o: o["wynik"])


def pokaz_wyniki(oceny):
    print(f"{'liczby':<12}{'MAE przekątna':>15}{'MAE asymetria':>15}{'WYNIK':>9}{'remisy %':>10}")
    for o in oceny:
        opis = "".join(map(str, o["liczby"]))
        if sum(o["liczby"]) == 0:
            opis += " (klasyczne)"
        if sum(o["liczby"]) == 9:
            opis += " (odwrócone)"
        print(f"{opis:<12}{o['mae_przekatna']:>15.3f}{o['mae_asymetria']:>15.3f}{o['wynik']:>9.3f}{o['remisy']:>10.1f}")


def main_skan():
    ustawienia = rozne_ustawienia()
    print(f"Różnych gier do sprawdzenia: {len(ustawienia)} "
          f"({main_v2.ALGORYTM_X.upper()} vs {main_v2.ALGORYTM_O.upper()}, {main_v2.TYP_RUCHU})")

    print(f"\n--- ETAP 1: siatka {len(WARTOSCI_P_ETAP1)}x{len(WARTOSCI_P_ETAP1)}, {GIER_ETAP1} gier na komórkę ---")
    oceny1 = ocen(ustawienia, WARTOSCI_P_ETAP1, GIER_ETAP1)
    pokaz_wyniki(oceny1)

    najlepsze = [o["liczby"] for o in oceny1[:ILE_DO_ETAPU2]]
    print(f"\n--- ETAP 2: {len(najlepsze)} najlepszych, siatka {len(WARTOSCI_P_ETAP2)}x{len(WARTOSCI_P_ETAP2)}, "
          f"{GIER_ETAP2} gier na komórkę ---")
    oceny2 = ocen(najlepsze, WARTOSCI_P_ETAP2, GIER_ETAP2)
    pokaz_wyniki(oceny2)

    wygrane = oceny2[0]["liczby"]
    print("\nNajbardziej sprawiedliwe ustawienie:")
    for r in range(3):
        print("  ", *wygrane[3 * r:3 * r + 3])
    print(f"\n PARAMETRY_WARIANTU = {{\"liczby\": {wygrane}}}")


if __name__ == "__main__":
    main_skan()
