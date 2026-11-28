"""
Symulacja gier komputer vs komputer w kółko i krzyżyk.
MCTS / Minmax z parametrem p dla każdego gracza.
"""

import math
import random
from multiprocessing import Pool, cpu_count
import matplotlib.pyplot as plt
import numpy as np


# algorytmy gry (min-max, MCTS, ruch losowy)

winning_lines = [ (0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6) ]
def check_winner(board):
    for a, b, c in winning_lines:
        if board[a] == board[b] == board[c] and board[a] != ' ':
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



#  symulacja i heatmapy

#  config
ALGORYTM_X = "mcts"          
ALGORYTM_O = "mcts"  
ITERACJE_MCTS = 100 
TYP_RUCHU = "losowy" # lub "prawie_losowy"
WARTOSCI_P_X = [round(x, 2) for x in np.linspace(0, 1, 11)]   
WARTOSCI_P_O = [round(x, 2) for x in np.linspace(0, 1, 11)] 
LICZBA_GIER = 300            
PROCESY = max(1, cpu_count() - 1)   
SEED = 19
       
cache = {}  

def ruch_algorytmu(board, player, algorytm):
    if algorytm == "mcts":
        return get_mcts_move(board, player, ITERACJE_MCTS)
    if algorytm == "minmax":
        klucz = (tuple(board), player)
        if klucz not in cache:
            cache[klucz] = get_minmax_move(board, player)
        return cache[klucz]
    raise ValueError(f"Nieznany algorytm: {algorytm!r} (dozwolone: 'mcts', 'minmax')")

def zagraj_partie(p_x, p_o):
    p = {'X': p_x, 'O': p_o}
    algorytmy = {'X': ALGORYTM_X, 'O': ALGORYTM_O}
    board = [' '] * 9
    player = 'X'
    while check_winner(board) is None:
        if random.random() < p[player]:
            move = ruch_algorytmu(board, player, algorytmy[player])
        elif TYP_RUCHU == "prawie_losowy":
            move = get_almost_random_move(board, player)
        else:
            move = get_random_move(board)
        board[move] = player
        player = 'O' if player == 'X' else 'X'
    return check_winner(board)


def graj_pare(para):
    p_x, p_o = para
    random.seed(f"{SEED}-{p_x}-{p_o}")
    wyniki = {'X': 0, 'O': 0, 'Draw': 0}
    for _ in range(LICZBA_GIER):
        wyniki[zagraj_partie(p_x, p_o)] += 1
    return wyniki


def rysuj_heatmape(wyniki):
    # +0.5 zeby uniknac log(0) i dzielenia przez 0
    dane = np.array([np.log((w['X'] + 0.5) / (w['O'] + 0.5)) for w in wyniki])
    dane = dane.reshape(len(WARTOSCI_P_X), len(WARTOSCI_P_O))
    m = max(np.abs(dane).max(), 1)   # zeby 0 bylo w srodku
    plt.figure(figsize=(9, 7))
    plt.imshow(dane, cmap="RdYlGn", vmin=-m, vmax=m, origin="lower")
    plt.colorbar()
    plt.xticks(range(len(WARTOSCI_P_O)), [f"{p:.1f}" for p in WARTOSCI_P_O])
    plt.yticks(range(len(WARTOSCI_P_X)), [f"{p:.1f}" for p in WARTOSCI_P_X])
    plt.xlabel("p dla O")
    plt.ylabel("p dla X")
    plt.title("Logarytm szans wygranej X względem O")
    for i in range(len(WARTOSCI_P_X)):
        for j in range(len(WARTOSCI_P_O)):
            plt.text(j, i, f"{dane[i, j]:.1f}", ha="center", va="center")
    plt.savefig("heatmapa.png", dpi=200)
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
