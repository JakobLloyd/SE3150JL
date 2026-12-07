import pytest
from raffle import Raffle

def describe_Raffle():
    def describe_initializer():
        def it_gets_created_with_a_ticket_count():
            r = Raffle(20)
            assert r.get_ticket_count() == 20

    def describe_is_winner():
        def it_is_a_winner_when_it_matches():
            r = Raffle(20)
            assert r.is_winner(7, 7) is True

        def it_is_not_a_winner_when_it_does_not_match():
            r = Raffle(20)
            assert r.is_winner(3, 7) is False

        def it_accepts_the_first_ticket():
            r = Raffle(20)
            assert r.is_winner(1, 1) is True

        def it_accepts_the_last_ticket():
            r = Raffle(20)
            assert r.is_winner(20, 20) is True

        def it_rejects_a_ticket_below_the_range():
            r = Raffle(20)
            assert r.is_winner(0, 0) is False

        def it_rejects_a_ticket_above_the_range():
            r = Raffle(20)
            assert r.is_winner(21, 21) is False

    def describe_play_many():
        def it_returns_the_number_of_draws_when_it_wins(mocker):
            r = Raffle(20)
            mocker.patch.object(r, "draw_ticket", side_effect=[3, 7, 5])
            mocker.patch.object(r, "is_winner", side_effect=[False, False, True])
            assert r.play_many(5, 10) == 3
            assert r.draw_ticket.call_count == 3

        def it_returns_minus_one_when_it_never_wins(mocker):
            r = Raffle(20)
            draw = mocker.patch.object(r, "draw_ticket", return_value=3)
            mocker.patch.object(r, "is_winner", return_value=False)
            assert r.play_many(5, 4) == -1
            assert draw.call_count == 4

        def it_can_win_on_the_first_draw(mocker):
            r = Raffle(20)
            draw = mocker.patch.object(r, "draw_ticket", return_value=5)
            mocker.patch.object(r, "is_winner", return_value=True)
            assert r.play_many(5, 10) == 1
            draw.assert_called_once()

        def it_can_win_on_the_last_draw(mocker):
            r = Raffle(20)
            mocker.patch.object(r, "draw_ticket", return_value=5)
            mocker.patch.object(r, "is_winner", side_effect=[False, False, True])
            assert r.play_many(5, 3) == 3

        def it_does_not_draw_when_max_draws_is_zero(mocker):
            r = Raffle(20)
            draw = mocker.patch.object(r, "draw_ticket")
            assert r.play_many(5, 0) == -1
            draw.assert_not_called()

        def it_does_not_draw_when_max_draws_is_negative(mocker):
            r = Raffle(20)
            draw = mocker.patch.object(r, "draw_ticket")
            assert r.play_many(5, -3) == -1
            draw.assert_not_called()

        def it_checks_each_ticket_against_the_winning_ticket(mocker):
            r = Raffle(20)
            mocker.patch.object(r, "draw_ticket", side_effect=[3, 4])
            check = mocker.patch.object(r, "is_winner", return_value=False)
            r.play_many(9, 2)
            assert check.call_args_list == [mocker.call(3, 9), mocker.call(4, 9)]

        def it_uses_the_real_check_when_only_the_draw_is_stubbed(mocker):
            r = Raffle(20)
            mocker.patch.object(r, "draw_ticket", side_effect=[3, 7, 5])
            assert r.play_many(5, 10) == 3
