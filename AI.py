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

    is_maximizing = (gra.aktualny_gracz == player)
    best_score = -math.inf if is_maximizing else math.inf

    for move in gra.legalne_ruchy():
        nastepna = gra.kopiuj()
        nastepna.wykonaj_ruch(move)
        score = minmax(nastepna, depth + 1, player, memo)
        if is_maximizing:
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
    ruchy = gra.legalne_ruchy()
    return random.choice(ruchy) if ruchy else None


def get_almost_random_move(gra):
    ruchy = gra.legalne_ruchy()
    if not ruchy:
        return None

    opponent = 'O' if gra.aktualny_gracz == 'X' else 'X'
    for move in ruchy:
        test = gra.kopiuj()
        test.board[move] = opponent
        if test.sprawdz_wygrana() == opponent:
            return move
    return random.choice(ruchy)


class MCTSNode:
    def __init__(self, gra, parent=None, move=None, player_just_moved=None):
        self.gra = gra
        self.parent = parent
        self.move = move
        self.player_just_moved = player_just_moved
        self.children = []
        self.wins = 0
        self.visits = 0
        self.untried_moves = gra.legalne_ruchy()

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
        next_gra = self.gra.kopiuj()
        gracz_wykonujacy = next_gra.aktualny_gracz
        next_gra.wykonaj_ruch(move)
        child_node = MCTSNode(next_gra, parent=self, move=move, player_just_moved=gracz_wykonujacy)
        self.children.append(child_node)
        return child_node

    def update(self, result):
        self.visits += 1
        self.wins += result


def get_mcts_move(gra, iterations=500):
    root = MCTSNode(gra.kopiuj(), player_just_moved=None)

    for _ in range(iterations):
        node = root

        while not node.untried_moves and node.children:
            node = node.select_child()

        if node.untried_moves and node.gra.sprawdz_wygrana() is None:
            node = node.expand()

        rollout_gra = node.gra.kopiuj()
        while rollout_gra.sprawdz_wygrana() is None:
            move = random.choice(rollout_gra.legalne_ruchy())
            rollout_gra.wykonaj_ruch(move)

        winner = rollout_gra.sprawdz_wygrana()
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