from raffle import Raffle

raffle = Raffle(20)
print("is 7 a winner when 7 is drawn?", raffle.is_winner(7, 7))
print("is 3 a winner when 7 is drawn?", raffle.is_winner(3, 7))

draws = raffle.play_many(7, 50)
if draws == -1:
    print("nobody won in 50 draws")
else:
    print("won after", draws, "draws")
