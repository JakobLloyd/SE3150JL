import os.path
import pickle


class ScoreBoard:

    def __init__(self, filename="scores.pkl"):
        self.fname = filename
        if not os.path.isfile(self.fname):
            self.save_scores({})

    def load_scores(self):
        needs_reset = False
        try:
            with open(self.fname, 'rb') as f:
                scores = pickle.load(f)
        except (pickle.UnpicklingError, EOFError):
            scores = {}
            needs_reset = True
        if not isinstance(scores, dict):
            scores = {}
            needs_reset = True
        if needs_reset:
            self.save_scores(scores)
        return scores

    def save_scores(self, scores):
        with open(self.fname, 'wb') as f:
            pickle.dump(scores, f)

    def record(self, name, score):
        scores = self.load_scores()
        if name in scores and score <= scores[name]:
            return False
        scores[name] = score
        self.save_scores(scores)
        return True

    def best(self, name):
        return self.load_scores().get(name)

    def top(self, n):
        if n <= 0:
            return []
        scores = self.load_scores()
        ranked = sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))
        return ranked[:n]
