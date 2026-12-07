from guesser import Guesser

g = Guesser(1, 10)
print("range:", g.get_range())
print("guess 3, secret 7:", g.check(3, 7))
print("guess 9, secret 7:", g.check(9, 7))
print("guess 7, secret 7:", g.check(7, 7))
print("guess 11, secret 7:", g.check(11, 7))

hints = g.play(7, 20)
print("hints from a game:", hints)
