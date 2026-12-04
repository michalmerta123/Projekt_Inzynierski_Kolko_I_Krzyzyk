import math
import random


def minmax(gra, depth, player, memo):
    klucz = (gra.klucz_stanu(), player)
    if klucz in memo:
        return memo[klucz]

    opponent = 'O' if player == 'X' else 'X'
    winner = gra.sprawdz_wygrana()
    if winner == player:
        return 10 - depth
    elif winner == opponent:
        return depth - 10
    elif winner == 'Draw':
        return 0

    maksymalizuje = (gra.aktualny_gracz == player)
    best_score = -math.inf if maksymalizuje else math.inf

    for move in gra.legalne_ruchy():
        nastepna = gra.kopiuj()
        nastepna.wykonaj_ruch(move)
        score = minmax(nastepna, depth + 1, player, memo)
        if maksymalizuje:
            best_score = max(score, best_score)
        else:
            best_score = min(score, best_score)

    memo[klucz] = best_score
    return best_score


def get_minmax_move(gra, cache):
    klucz = gra.klucz_stanu()
    if klucz in cache:
        return cache[klucz]

    player = gra.aktualny_gracz
    best_score = -math.inf
    best_move = -1
    memo = {}

    for move in gra.legalne_ruchy():
        nastepna = gra.kopiuj()
        nastepna.wykonaj_ruch(move)
        score = minmax(nastepna, 0, player, memo)
        if score > best_score:
            best_score = score
            best_move = move

    cache[klucz] = best_move
    return best_move


def get_random_move(gra):
    return random.choice(gra.legalne_ruchy())


def get_almost_random_move(gra):
    ruchy = gra.legalne_ruchy()
    opponent = 'O' if gra.aktualny_gracz == 'X' else 'X'
    for move in ruchy:
        test = gra.kopiuj()
        test.board[move] = opponent
        if test.sprawdz_wygrana() == opponent:
            return move
    return random.choice(ruchy)


class MCTSNode:
    def __init__(self, gra, parent=None, move=None, kto_gral=None):
        self.gra = gra
        self.parent = parent
        self.move = move
        self.kto_gral = kto_gral
        self.children = []
        self.wins = 0
        self.visits = 0
        self.wolne_ruchy = gra.legalne_ruchy()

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
        move = self.wolne_ruchy.pop()
        next_gra = self.gra.kopiuj()
        gracz = next_gra.aktualny_gracz
        next_gra.wykonaj_ruch(move)
        child = MCTSNode(next_gra, parent=self, move=move, kto_gral=gracz)
        self.children.append(child)
        return child

    def update(self, wynik):
        self.visits += 1
        self.wins += wynik


def get_mcts_move(gra, iterations=500):
    root = MCTSNode(gra.kopiuj(), kto_gral=None)

    for _ in range(iterations):
        node = root

        while not node.wolne_ruchy and node.children:
            node = node.select_child()

        if node.wolne_ruchy and node.gra.sprawdz_wygrana() is None:
            node = node.expand()

        symulacja = node.gra.kopiuj()
        while symulacja.sprawdz_wygrana() is None:
            move = random.choice(symulacja.legalne_ruchy())
            symulacja.wykonaj_ruch(move)

        winner = symulacja.sprawdz_wygrana()
        while node is not None:
            if winner == node.kto_gral:
                wynik = 1
            elif winner == 'Draw':
                wynik = 0.5
            else:
                wynik= 0
            node.update(wynik)
            node = node.parent

    best_child = max(root.children, key=lambda c: c.visits)
    return best_child.move