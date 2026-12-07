import random


class Guesser:

    def __init__(self, low, high):
        self.low = low
        self.high = high

    def get_range(self):
        return (self.low, self.high)

    def make_guess(self):
        return random.randint(self.low, self.high)

    def check(self, guess, secret):
        if guess < self.low or guess > self.high:
            return "invalid"
        if guess < secret:
            return "low"
        if guess > secret:
            return "high"
        return "correct"

    def play(self, secret, max_guesses):
        hints = []
        while len(hints) < max_guesses:
            hint = self.check(self.make_guess(), secret)
            hints.append(hint)
            if hint == "correct":
                break
        return hints
