# Trzymane zwycięskie ułożenia (planszę uznajemy jako listę 9 pól)
WINNING_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8), #wiersze
    (0, 3, 6), (1, 4, 7), (2, 5, 8), #kolumny
    (0, 4, 8), (2, 4, 6) # przekątne
]


class KlasyczneTTT:
    """ Klasa odpowiedzialna za przetrzymywanie stanu gry dla klasycznego kółka i krzyżyk """
    nazwa = "Klasyczne_TTT"

    def __init__(self):
        self.board = [' '] * 9 #Plansza, na początku pusta
        self.aktualny_gracz = 'X' #Przetrzymuje kto aktualnie wykonuje ruch, zaczynamy zawsze od X
        self.nr_ruchu = 0 #Licznik ruchów
        self.role = {'X': 'X', 'O': 'O'} #przetrzymuje, czy gracze grają tym, czym zaczęli, czy się zamienili. Potrzebne do PieRuleTTT

    def legalne_ruchy(self): #Zwraca wszystkie puste miejsca na planszy
        return [i for i, pole in enumerate(self.board) if pole == ' ']

    def wykonaj_ruch(self, pole): #Wykonuje wybrany ruch
        self.board[pole] = self.aktualny_gracz
        self.nr_ruchu += 1
        self._zmien_gracza()

    def _zmien_gracza(self):
        self.aktualny_gracz = 'O' if self.aktualny_gracz == 'X' else 'X'

    def sprawdz_wygrana(self): #Sprawdza czy gra się zakończyła i kto wygrał
        for a, b, c in WINNING_LINES:
            if self.board[a] == self.board[b] == self.board[c] and self.board[a] != ' ':
                return self.board[a]
        if ' ' not in self.board:
            return 'Draw'
        return None

    def kopiuj(self): #Skopiowanie aktualnej gry, potrzebne do symulacji MCTS i MIN-MAX
        kopia = self.__class__() #Tworzy nowy obiekt tej samej klasy co poprzedni
        kopia.board = list(self.board)
        kopia.aktualny_gracz = self.aktualny_gracz
        kopia.nr_ruchu = self.nr_ruchu
        return kopia

    def klucz_stanu(self): #Pamięć potrzebna do Min-Max, żeby nie liczyć tego samego wiele razy
        return (tuple(self.board), self.aktualny_gracz, self.nr_ruchu)

    def zamien_role(self): #Zamienia role, potrzebne do PieRule
        self.role['X'], self.role['O'] = self.role['O'], self.role['X']


class SekwencjaTTT(KlasyczneTTT):
    """ Klasa dziedziczaca z klasycznej wersji, potrzebna do wersji z XOOXOXOXO """
    nazwa = "Sekwencja_XOOXOXOXO"
    SEKWENCJA = ['X', 'O', 'O', 'X', 'O', 'X', 'O', 'X', 'O'] #Sekwencja ruchów po kolei

    def _zmien_gracza(self): #Zmiana metody zamiany gracza, zamiast zamiany, odczytuje ze słownika kto gra następny
        if self.nr_ruchu < len(self.SEKWENCJA):
            self.aktualny_gracz = self.SEKWENCJA[self.nr_ruchu]

class PieRuleTTT(KlasyczneTTT):
    """ Klasa dziedziczaca z klasycznej wersji, potrzebna do wersji z mozliwoscia zabrania pierwszego ruchu """
    nazwa = "Pie_Rule"
    SILNE_OTWARCIA = {0, 2, 4, 6, 8} #Te otwarcia uznajemy za silne, a więc opłacalne do zamiany

    def czy_decyzja_o_zamianie(self): #Sprawdza, czy mamy podejmować decyzję o zamianie. Jest ona mozliwa tylko po pierwszym ruchu gracza "X"
        return self.nr_ruchu == 1

    def czy_oplaca_sie_zamienic(self): #Sprawdza czy się opłaca zamieniać, czyli czy jest uznawany za silne otwarcie
        pierwszy_ruch = self.board.index('X')
        return pierwszy_ruch in self.SILNE_OTWARCIA

class OdwroconeTTT(KlasyczneTTT):
    """ Klasa dziedziczaca z klasycznej wersji, potrzebna do wersji z odwroceniem zasad przegrywania i wygrywania """
    nazwa = "Odwrocone_TTT"

    def sprawdz_wygrana(self):
        for a, b, c in WINNING_LINES:
            if self.board[a] == self.board[b] == self.board[c] and self.board[a] != ' ':
                return 'O' if self.board[a] == 'X' else 'X'
        if ' ' not in self.board:
            return 'Draw'
        return None