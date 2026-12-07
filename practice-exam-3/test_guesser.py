import pytest
from guesser import Guesser


def describe_Guesser():

    def describe_initializer():
        def it_gets_created_with_a_range():
            g = Guesser(1, 10)
            assert g.get_range() == (1, 10)

    def describe_check():
        def it_says_low_when_the_guess_is_below_the_secret():
            g = Guesser(1, 10)
            assert g.check(3, 7) == "low"

        def it_says_high_when_the_guess_is_above_the_secret():
            g = Guesser(1, 10)
            assert g.check(9, 7) == "high"

        def it_says_correct_when_the_guess_matches():
            g = Guesser(1, 10)
            assert g.check(7, 7) == "correct"

        def it_accepts_the_lowest_guess():
            g = Guesser(1, 10)
            assert g.check(1, 1) == "correct"

        def it_accepts_the_highest_guess():
            g = Guesser(1, 10)
            assert g.check(10, 10) == "correct"

        def it_says_invalid_below_the_range():
            g = Guesser(1, 10)
            assert g.check(0, 0) == "invalid"

        def it_says_invalid_above_the_range():
            g = Guesser(1, 10)
            assert g.check(11, 11) == "invalid"

        def it_never_says_correct_when_the_secret_is_outside_the_range():
            g = Guesser(1, 10)
            assert g.check(10, 11) == "low"

    def describe_play():
        def it_stops_at_the_correct_guess(mocker):
            g = Guesser(1, 10)
            mocker.patch.object(g, "make_guess", side_effect=[3, 9, 7, 5])
            mocker.patch.object(g, "check", side_effect=["low", "high", "correct", "low"])
            assert g.play(7, 10) == ["low", "high", "correct"]
            assert g.make_guess.call_count == 3

        def it_returns_every_hint_when_it_never_wins(mocker):
            g = Guesser(1, 10)
            guess = mocker.patch.object(g, "make_guess", return_value=3)
            mocker.patch.object(g, "check", return_value="low")
            assert g.play(7, 4) == ["low", "low", "low", "low"]
            assert guess.call_count == 4

        def it_can_win_on_the_first_guess(mocker):
            g = Guesser(1, 10)
            guess = mocker.patch.object(g, "make_guess", return_value=7)
            mocker.patch.object(g, "check", return_value="correct")
            assert g.play(7, 10) == ["correct"]
            guess.assert_called_once()

        def it_can_win_on_the_last_guess(mocker):
            g = Guesser(1, 10)
            mocker.patch.object(g, "make_guess", return_value=5)
            mocker.patch.object(g, "check", side_effect=["low", "high", "correct"])
            assert g.play(7, 3) == ["low", "high", "correct"]

        def it_does_not_guess_when_max_guesses_is_zero(mocker):
            g = Guesser(1, 10)
            guess = mocker.patch.object(g, "make_guess")
            assert g.play(7, 0) == []
            guess.assert_not_called()

        def it_does_not_guess_when_max_guesses_is_negative(mocker):
            g = Guesser(1, 10)
            guess = mocker.patch.object(g, "make_guess")
            assert g.play(7, -2) == []
            guess.assert_not_called()

        def it_checks_each_guess_against_the_secret(mocker):
            g = Guesser(1, 10)
            mocker.patch.object(g, "make_guess", side_effect=[3, 4])
            check = mocker.patch.object(g, "check", return_value="low")
            g.play(9, 2)
            assert check.call_args_list == [mocker.call(3, 9), mocker.call(4, 9)]

        def it_counts_an_invalid_guess_as_a_guess(mocker):
            g = Guesser(1, 10)
            mocker.patch.object(g, "make_guess", side_effect=[99, 7])
            assert g.play(7, 5) == ["invalid", "correct"]

        def it_uses_the_real_check_when_only_the_guess_is_stubbed(mocker):
            g = Guesser(1, 10)
            mocker.patch.object(g, "make_guess", side_effect=[3, 9, 7])
            assert g.play(7, 10) == ["low", "high", "correct"]
