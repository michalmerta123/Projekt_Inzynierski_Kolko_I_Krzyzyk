WINNING_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8), #wiersze
    (0, 3, 6), (1, 4, 7), (2, 5, 8), #kolumny
    (0, 4, 8), (2, 4, 6) # przekatne
]


class KlasyczneTTT:
    nazwa = 'KlaysczneTTT'
    
    def __init__(self):
        self.board = [' '] * 9 
        self.aktualny_gracz = 'X' 
        self.nr_ruchu = 0 
        self.role = {'X': 'X', 'O': 'O'} #przetrzymuje, czy gracze grają tym, czym zaczęli, czy się zamienili - potrzebne do PieRuleTTT

    def legalne_ruchy(self): 
        return [i for i, pole in enumerate(self.board) if pole == ' ']

    def wykonaj_ruch(self, pole): 
        self.board[pole] = self.aktualny_gracz
        self.nr_ruchu += 1
        self._zmien_gracza()

    def _zmien_gracza(self):
        self.aktualny_gracz = 'O' if self.aktualny_gracz == 'X' else 'X'

    def sprawdz_wygrana(self):
        for a, b, c in WINNING_LINES:
            if self.board[a] == self.board[b] == self.board[c] and self.board[a] != ' ':
                return self.board[a]
        if ' ' not in self.board:
            return 'Draw'
        return None

    def kopiuj(self): #
        kopia = self.__class__()
        kopia.board = list(self.board)
        kopia.aktualny_gracz = self.aktualny_gracz
        kopia.nr_ruchu = self.nr_ruchu
        return kopia

    def klucz_stanu(self): #pamiec potrzebna do minmax, żeby nie liczyć tego samego wiele razy
        return (tuple(self.board), self.aktualny_gracz, self.nr_ruchu)

    def zamien_role(self): #zamienia role - potrzebne do PieRule
        self.role['X'], self.role['O'] = self.role['O'], self.role['X']


class SekwencjaTTT(KlasyczneTTT):
    nazwa = "Sekwencja_XOOXOXOXO"
    SEKWENCJA = ['X', 'O', 'O', 'X', 'O', 'X', 'O', 'X', 'O']

    def _zmien_gracza(self):
        if self.nr_ruchu < len(self.SEKWENCJA):
            self.aktualny_gracz = self.SEKWENCJA[self.nr_ruchu]

class PieRuleTTT(KlasyczneTTT):
    nazwa = "Pie_Rule"
    SILNE_OTWARCIA = {0, 2, 4, 6, 8} #rogi i srodek

    def czy_decyzja_o_zamianie(self):
        return self.nr_ruchu == 1

    def czy_oplaca_sie_zamienic(self):
        return self.board.index('X') in self.SILNE_OTWARCIA

class OdwroconeTTT(KlasyczneTTT):
    nazwa = "Odwrocone_TTT"

    def sprawdz_wygrana(self):
        for a, b, c in WINNING_LINES:
            if self.board[a] == self.board[b] == self.board[c] and self.board[a] != ' ':
                return 'O' if self.board[a] == 'X' else 'X'
        if ' ' not in self.board:
            return 'Draw'
        return None

class ParzystaSumaTTT(KlasyczneTTT):
    nazwa = "Parzysta_suma"

    def __init__(self, liczby=(0,) * 9):
        super().__init__()
        self.liczby = tuple(liczby)

    def kopiuj(self):
        kopia = super().kopiuj()
        kopia.liczby = self.liczby
        return kopia

    def klucz_stanu(self):
        return super().klucz_stanu() + (self.liczby,)

    def sprawdz_wygrana(self):
        wlasciciel = None
        parzysta = False
        for a, b, c in WINNING_LINES:
            if self.board[a] == self.board[b] == self.board[c] and self.board[a] != ' ':
                wlasciciel = self.board[a]
                if (self.liczby[a] + self.liczby[b] + self.liczby[c]) % 2 == 0:
                    parzysta = True #przy 2 liniach naraz wystarczy jedna parzysta
        if wlasciciel is not None:
            if parzysta:
                return wlasciciel
            return 'O' if wlasciciel == 'X' else 'X'
        if ' ' not in self.board:
            return 'Draw'
        return None
