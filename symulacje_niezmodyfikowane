import math
import random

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

        if node.untried_moves:
            node = node.expand()
            state[node.move] = node.player_just_moved
            current_player = node.player_just_moved

        rollout_state = list(state)
        rollout_player = current_player
        while check_winner(rollout_state) is None:
            possible_moves = []
            for i in range(len(board)):
                if board[i] == ' ':
                    possible_moves.append(i)
            move = random.choice(possible_moves)
            rollout_player = 'O' if rollout_player == 'X' else 'X'
            rollout_state[move] = rollout_player

        winner = check_winner(rollout_state)
        while node is not None:
            if winner == node.player_just_moved:
                result = 1
            elif winner == 'Remis':
                result = 0.5
            else:
                result = 0
            node.update(result)
            node = node.parent

    best_child = max(root.children, key=lambda c: c.visits)
    return best_child.move
