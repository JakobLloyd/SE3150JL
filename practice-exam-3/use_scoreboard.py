import os
import tempfile

from scoreboard import ScoreBoard

# a throwaway file, so this does not touch your scores.pkl
path = os.path.join(tempfile.mkdtemp(), "demo.pkl")
board = ScoreBoard(path)

print("record ann 50:", board.record("ann", 50))
print("record bob 70:", board.record("bob", 70))
print("record ann 40:", board.record("ann", 40))
print("record ann 90:", board.record("ann", 90))
print("best of ann:", board.best("ann"))
print("best of zed:", board.best("zed"))
print("top 2:", board.top(2))
