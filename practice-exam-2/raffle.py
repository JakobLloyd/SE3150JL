import random

class Raffle:
    def __init__(self, ticket_count):
        self.ticket_count = ticket_count

    def get_ticket_count(self):
        return self.ticket_count

    def draw_ticket(self):
        return random.randint(1, self.ticket_count)

    def is_winner(self, ticket, winning):
        if ticket < 1 or ticket > self.ticket_count:
            return False
        return ticket == winning

    def play_many(self, winning, max_draws):
        draws = 0
        while draws < max_draws:
            draws += 1
            if self.is_winner(self.draw_ticket(), winning):
                return draws
        return -1
