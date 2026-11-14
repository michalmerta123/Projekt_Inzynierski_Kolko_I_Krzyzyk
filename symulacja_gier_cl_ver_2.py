"""
Symulacja gier komputer vs komputer (kółko i krzyżyk).

Każdy gracz ma własny parametr (p_X dla X, p_O dla O) i w każdym ruchu:
  - z prawdopodobieństwem p   -> gra ruch algorytmu ("idealnie"),
  - z prawdopodobieństwem 1-p -> gra ruch słaby (losowy).
Czyli p = 0 oznacza grę całkowicie losową, p = 1 grę w pełni algorytmiczną.

Dla każdej pary (p_X, p_O) rozgrywane jest LICZBA_GIER partii. Na końcu rysowane
są 3 heatmapy (oś pionowa = p_X, pozioma = p_O): % wygranych X, % wygranych O
i % remisów, w skali zielony (dużo) - czerwony (mało).
"""

import csv
import math
import random
import time
from multiprocessing import Pool, cpu_count

import matplotlib.pyplot as plt
import numpy as np

# =====================================================================
#  CZĘŚĆ 1: algorytmy gry (min-max, MCTS, ruchy losowe)
# =====================================================================

def check_winner(board):
    winning_settings = [ (0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6) ]
    for a, b, c in winning_settings:
        if board[a] == board[b] == board[c] and board[a]!= ' ':
            return board[a]
    if ' ' not in board:
        return 'Draw'
    return None

def minmax(board, depth, is_maximizing, player):
    opponent = 'O' if player == 'X' else 'X'
    winner = check_winner(board)
    if winner == player:
        return 10 - depth
    elif winner == opponent:
        return depth - 10
    elif winner == 'Draw':
        return 0
    empty_spaces = []
    for i in range(len(board)):
        if board[i] == ' ':
            empty_spaces.append(i)

    if is_maximizing:
        best_score = -math.inf
        for space in empty_spaces:
            board[space] = player
            score = minmax(board, depth + 1, False, player)
            board[space] = ' '
            best_score = max(score, best_score)
        return best_score
    else:
        best_score = math.inf
        for space in empty_spaces:
            board[space] = opponent
            score = minmax(board, depth + 1, True, player)
            board[space] = ' '
            best_score = min(score, best_score)
        return best_score

def get_minmax_move(board, player):
    best_score = -math.inf
    best_move = -1
    empty_spaces = []
    for i in range(len(board)):
        if board[i] == ' ':
            empty_spaces.append(i)
    for space in empty_spaces:
        board[space] = player
        score = minmax(board, 0, False, player)
        board[space] = ' '
        if score > best_score:
            best_score = score
            best_move = space
    return best_move

def get_random_move(board):
    empty_spaces = []
    for i in range(len(board)):
        if board[i] == ' ':
            empty_spaces.append(i)
    if not empty_spaces:
        return None
    return random.choice(empty_spaces)

def get_almost_random_move(board, player):
    opponent = 'O' if player == 'X' else 'X'
    empty_spaces = []
    for i in range(len(board)):
        if board[i] == ' ':
            empty_spaces.append(i)
    
    if not empty_spaces:
        return None

    for space in empty_spaces:
        board[space] = opponent
        if check_winner(board) == opponent:
            board[space] = ' '
            return space
        board[space] = ' '
    return random.choice(empty_spaces)

class mctsnode:
    def __init__(self, board, parent = None, move = None, player_just_moved = None):
        self.board = board
        self.parent = parent
        self.move = move
        self.player_just_moved = player_just_moved
        self.children = []
        self.wins = 0
        self.visits = 0
        self.untried_moves = []
        for i in range(len(board)):
            if board[i] == ' ':
                self.untried_moves.append(i)

    def select_child(self):
        best_score = -1
        best_child = None
        for child in self.children:
            exploit = child.wins / child.visits
            explore = math.sqrt(2 * math.log(self.visits) / child.visits)
            score = exploit + explore
            if score > best_score:
                best_score = score
                best_child = child
        return best_child
    
    def expand(self):
        move = self.untried_moves.pop()
        next_board = list(self.board)
        next_player = 'O' if self.player_just_moved == 'X' else 'X'
        next_board[move] = next_player
        child_node = mctsnode(next_board, parent = self, move = move, player_just_moved = next_player)
        self.children.append(child_node)
        return child_node

    def update(self, result):
        self.visits += 1
        self.wins += result

def get_mcts_move(board, player, iterations = 1000):
    opponent = 'O' if player == 'X' else 'X'
    root = mctsnode(board, player_just_moved = opponent)
    for _ in range(iterations):
        node = root
        state = list(board)
        current_player = opponent

        while not node.untried_moves and node.children:
            node = node.select_child()
            state[node.move] = node.player_just_moved
            current_player = node.player_just_moved

        if node.untried_moves and check_winner(state) is None:
            node = node.expand()
            state[node.move] = node.player_just_moved
            current_player = node.player_just_moved

        rollout_state = list(state)
        rollout_player = current_player
        while check_winner(rollout_state) is None:
            possible_moves = []
            for i in range(len(rollout_state)):
                if rollout_state[i] == ' ':
                    possible_moves.append(i)
            move = random.choice(possible_moves)
            rollout_player = 'O' if rollout_player == 'X' else 'X'
            rollout_state[move] = rollout_player

        winner = check_winner(rollout_state)
        while node is not None:
            if winner == node.player_just_moved:
                result = 1
            elif winner == 'Draw':
                result = 0.5
            else:
                result = 0
            node.update(result)
            node = node.parent

    best_child = max(root.children, key=lambda c: c.visits)
    return best_child.move


# =====================================================================
#  CZĘŚĆ 2: symulacja i heatmapy
# =====================================================================

# =====================================================================
#  KONFIGURACJA - tutaj zmieniasz parametry eksperymentu
# =====================================================================
ALGORYTM_X = "mcts"          # "mcts" lub "minmax"
ALGORYTM_O = "minmax"          # "mcts" lub "minmax" (domyślnie ten sam co X)
ITERACJE_MCTS = 500         # liczba iteracji MCTS na jeden ruch
WARTOSCI_P_X = [round(x, 2) for x in np.linspace(0, 1, 11)]   # p dla gracza X: 0, 0.1, ..., 1
WARTOSCI_P_O = [round(x, 2) for x in np.linspace(0, 1, 11)]   # p dla gracza O
LICZBA_GIER = 100             # liczba partii dla każdej pary (p_X, p_O); par jest 11x11 = 121
SLABY_RUCH = "losowy"        # "losowy" (get_random_move) lub "prawie_losowy" (get_almost_random_move)
PROCESY = max(1, cpu_count() - 1)   # liczba procesów równoległych (1 = bez równoległości)
SEED = 42                    # ziarno losowości (None = za każdym razem inne wyniki)
PLIK_CSV = "wyniki.csv"
PLIK_HEATMAPY = "heatmapa.png"
POKAZ_WYKRES = True          # plt.show() na końcu
# =====================================================================

GRACZE = ("X", "O")          # X zawsze zaczyna
_cache_minmax = {}           # minmax jest deterministyczny -> zapamiętujemy ruchy dla pozycji


def ruch_algorytmu(board, player, algorytm, iteracje):
    """Ruch 'idealny' wybranym algorytmem."""
    if algorytm == "mcts":
        return get_mcts_move(list(board), player, iterations=iteracje)
    if algorytm == "minmax":
        klucz = (tuple(board), player)
        if klucz not in _cache_minmax:
            _cache_minmax[klucz] = get_minmax_move(list(board), player)
        return _cache_minmax[klucz]
    raise ValueError(f"Nieznany algorytm: {algorytm!r} (dozwolone: 'mcts', 'minmax')")


def slaby_ruch(board, player, tryb):
    """Ruch 'nieidealny'."""
    if tryb == "losowy":
        return get_random_move(board)
    if tryb == "prawie_losowy":
        return get_almost_random_move(board, player)
    raise ValueError(f"Nieznany tryb słabego ruchu: {tryb!r}")


def wybierz_ruch(board, player, algorytm, p, iteracje, tryb):
    """Z prawdopodobieństwem p ruch algorytmu, w przeciwnym razie ruch słaby."""
    if random.random() < p:
        return ruch_algorytmu(board, player, algorytm, iteracje)
    return slaby_ruch(board, player, tryb)


def zagraj_partie(p_gracza, algorytmy, iteracje, tryb):
    """Jedna partia; p_gracza = {'X': p_X, 'O': p_O}. Zwraca 'X', 'O' lub 'Draw'."""
    board = [' '] * 9
    tura = 0
    while True:
        wynik = check_winner(board)
        if wynik is not None:
            return wynik
        gracz = GRACZE[tura % 2]
        ruch = wybierz_ruch(board, gracz, algorytmy[gracz], p_gracza[gracz], iteracje, tryb)
        board[ruch] = gracz
        tura += 1


def _zadanie(args):
    """Zadanie dla procesu roboczego: n partii dla jednej pary (p_X, p_O)."""
    p_x, p_o, n, algorytmy, iteracje, tryb, seed = args
    if seed is not None:
        random.seed(seed)
    licznik = {"X": 0, "O": 0, "Draw": 0}
    for _ in range(n):
        licznik[zagraj_partie({"X": p_x, "O": p_o}, algorytmy, iteracje, tryb)] += 1
    return (p_x, p_o), licznik


def uruchom_eksperyment(algorytm_x=ALGORYTM_X, algorytm_o=ALGORYTM_O,
                        wartosci_p_x=WARTOSCI_P_X, wartosci_p_o=WARTOSCI_P_O,
                        liczba_gier=LICZBA_GIER, iteracje=ITERACJE_MCTS,
                        tryb=SLABY_RUCH, procesy=PROCESY, seed=SEED, rozmiar_paczki=10):
    """Zwraca słownik {(p_X, p_O): {'X': ..., 'O': ..., 'Draw': ...}}."""
    algorytmy = {"X": algorytm_x, "O": algorytm_o}
    # dzielimy gry na paczki, żeby równomiernie obciążyć procesy
    zadania = []
    nr = 0
    for p_x in wartosci_p_x:
        for p_o in wartosci_p_o:
            reszta = liczba_gier
            while reszta > 0:
                n = min(rozmiar_paczki, reszta)
                ziarno = None if seed is None else seed + nr
                zadania.append((p_x, p_o, n, algorytmy, iteracje, tryb, ziarno))
                reszta -= n
                nr += 1

    wyniki = {(px, po): {"X": 0, "O": 0, "Draw": 0}
              for px in wartosci_p_x for po in wartosci_p_o}
    start = time.time()

    def dodaj(k, wynik):
        klucz, licznik = wynik
        for r in licznik:
            wyniki[klucz][r] += licznik[r]
        print(f"\rUkończono {k}/{len(zadania)} paczek ({time.time()-start:.0f}s)", end="")

    if procesy > 1:
        with Pool(procesy) as pool:
            for k, wynik in enumerate(pool.imap_unordered(_zadanie, zadania), 1):
                dodaj(k, wynik)
    else:
        for k, zad in enumerate(zadania, 1):
            dodaj(k, _zadanie(zad))
    print()
    return wyniki


def zapisz_csv(wyniki, plik):
    with open(plik, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["p_X", "p_O", "wygrane_X", "wygrane_O", "remisy"])
        for (px, po) in sorted(wyniki):
            r = wyniki[(px, po)]
            w.writerow([px, po, r["X"], r["O"], r["Draw"]])


def rysuj_heatmapy(wyniki, tytul, plik=None, pokaz=True):
    """3 heatmapy (% wygranych X, % wygranych O, % remisów); oś pionowa = p_X, pozioma = p_O.
    Skala: zielony = dużo, czerwony = mało."""
    ps_x = sorted({k[0] for k in wyniki})
    ps_o = sorted({k[1] for k in wyniki})
    panele = [("X", "Wygrane X (zaczynający) [%]"), ("O", "Wygrane O [%]"), ("Draw", "Remisy [%]")]

    fig, osie = plt.subplots(1, 3, figsize=(20, 6.5))
    for ax, (klucz, nazwa) in zip(osie, panele):
        dane = np.array([[100 * wyniki[(px, po)][klucz] / sum(wyniki[(px, po)].values())
                          for po in ps_o] for px in ps_x])
        obraz = ax.imshow(dane, cmap="RdYlGn", vmin=0, vmax=100, origin="lower", aspect="auto")
        ax.set_xticks(range(len(ps_o)))
        ax.set_xticklabels([f"{p:g}" for p in ps_o])
        ax.set_yticks(range(len(ps_x)))
        ax.set_yticklabels([f"{p:g}" for p in ps_x])
        ax.set_xlabel("p dla gracza O")
        ax.set_ylabel("p dla gracza X")
        ax.set_title(nazwa)
        for i in range(len(ps_x)):
            for j in range(len(ps_o)):
                ax.text(j, i, f"{dane[i, j]:.0f}", ha="center", va="center", fontsize=8)
        fig.colorbar(obraz, ax=ax, fraction=0.046, pad=0.04)
    fig.suptitle(tytul, fontsize=14)
    fig.tight_layout()
    if plik:
        fig.savefig(plik, dpi=200)
        print(f"Zapisano heatmapy: {plik}")
    if pokaz:
        plt.show()
    plt.close(fig)


def main():
    print(f"X: {ALGORYTM_X}, O: {ALGORYTM_O}, iteracje MCTS: {ITERACJE_MCTS}, "
          f"gier na parę: {LICZBA_GIER}, słaby ruch: {SLABY_RUCH}, procesy: {PROCESY}")
    wyniki = uruchom_eksperyment()
    zapisz_csv(wyniki, PLIK_CSV)
    print(f"Zapisano wyniki: {PLIK_CSV}")
    if ALGORYTM_X == ALGORYTM_O:
        nazwa = ALGORYTM_X.upper()
    else:
        nazwa = f"X: {ALGORYTM_X.upper()} vs O: {ALGORYTM_O.upper()}"
    tytul = f"{nazwa}, {LICZBA_GIER} gier na każdą parę (p_X, p_O)"
    if "mcts" in (ALGORYTM_X, ALGORYTM_O):
        tytul = f"{nazwa}, {ITERACJE_MCTS} iter. MCTS, {LICZBA_GIER} gier na każdą parę (p_X, p_O)"
    rysuj_heatmapy(wyniki, tytul, PLIK_HEATMAPY, POKAZ_WYKRES)


if __name__ == "__main__":   # ten warunek jest konieczny przy multiprocessingu (Windows)
    main()
