import pytest
from raffle import Raffle

def describe_test_raffle():
    def describe_initializer():
        def it_gets_created_with_ticket_count():
            r = Raffle(20)
            assert r.get_ticket_count() == 20

        def it_gets_created_with_a_different_ticket_count():
            r = Raffle(50)
            assert r.get_ticket_count() == 50

    def describe_is_winner():
        def it_returns_true_for_winning_ticket():
            r = Raffle(20)
            assert r.is_winner(7, 7) is True

        def it_returns_false_for_non_winning_ticket():
            r = Raffle(20)
            assert r.is_winner(3, 7) is False

        def it_returns_false_for_invalid_ticket():
            r = Raffle(20)
            assert r.is_winner(0, 7) is False
            assert r.is_winner(21, 7) is False

        def it_returns_false_for_invalid_winning_ticket():
            r = Raffle(20)
            assert r.is_winner(7, 0) is False
            assert r.is_winner(7, 21) is False

    def describe_play_many():
        def it_returns_draws_when_winner_found(mocker):
            r = Raffle(20)
            mocker.patch.object(r, 'draw_ticket', side_effect=[1, 2, 3, 4, 5, 6, 7])
            draws = r.play_many(7, 50)
            assert draws == 7

        def it_returns_negative_one_when_no_winner_found(mocker):
            r = Raffle(20)
            mocker.patch.object(r, 'draw_ticket', side_effect=[1, 2, 3, 4, 5, 6, 8])
            draws = r.play_many(7, 7)
            assert draws == -1

        def it_returns_negative_one_when_no_winner_found_with_max_draws(mocker):
            r = Raffle(20)
            mocker.patch.object(r, 'draw_ticket', side_effect=[1, 2, 3, 4, 5, 6, 8])
            draws = r.play_many(7, 7)
            assert draws == -1

        def it_returns_negative_one_when_no_winner_found_with_max_draws_exceeded(mocker):
            r = Raffle(20)
            mocker.patch.object(r, 'draw_ticket', side_effect=[1, 2, 3, 4, 5, 6, 8])
            draws = r.play_many(7, 5)
            assert draws == -1

    


    
