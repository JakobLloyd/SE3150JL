import pytest
from brute import Brute

#test once like test circle.py
#For the bruteOnce method, do not use test doubles.
def describe_brute():
    def describe_bruteOnce():
        def it_returns_true_for_correct_password():
            brute = Brute("batman")
            assert brute.bruteOnce("batman") is True

        def it_returns_false_for_incorrect_password():
            brute = Brute("batman")
            assert brute.bruteOnce("wrong") is False

        def it_returns_false_for_empty_password():
            brute = Brute("batman")
            assert brute.bruteOnce("") is False

        def it_returns_false_for_long_incorrect_password():
            brute = Brute("batman")
            assert brute.bruteOnce("imbatmanandliveingothambutamfightingbane") is False

        def it_returns_true_for_special_characters():
            brute = Brute("b@tman!")
            assert brute.bruteOnce("b@tman!") is True

        def it_returns_false_for_special_characters():
            brute = Brute("b@tman!")
            assert brute.bruteOnce("batman") is False

        def it_returns_false_for_numeric_password():
            brute = Brute("676767")
            assert brute.bruteOnce("654321") is False

    #test many use mocks like squirrelserver
    #For the bruteMany method, implement test doubles for the hash and/or randomGuess methods as you deem appropriate.
    #For simplicity, avoid patching the hashlib module directly. Use stubs to force the desired test outcomes, and use mocks to verify correct implementation details.
    def describe_bruteMany():
        def it_returns_time_for_correct_password(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", return_value="batman")
            result = brute.bruteMany(limit=10)
            assert result > 0

        def it_checks_hash_for_each_guess(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1", "wrong2", "batman"])
            result = brute.bruteMany(limit=10)
            assert result > 0
            assert brute.randomGuess.call_count == 3

        def it_returns_minus_one_when_limit_reached(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", return_value="wrong")
            result = brute.bruteMany(limit=5)
            assert result == -1

        def it_checks_randomGuess_for_each_attempt(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1", "wrong2", "wrong3"])
            result = brute.bruteMany(limit=3)
            assert result == -1
            assert brute.randomGuess.call_count == 3

        def it_returns_minus_one_when_limit_is_zero(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", return_value="wrong")
            result = brute.bruteMany(limit=0)
            assert result == -1
            assert brute.randomGuess.call_count == 0

        def it_checks_randomGuess_for_each_attempt_with_limit_zero(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1", "wrong2"])
            result = brute.bruteMany(limit=0)
            assert result == -1
            assert brute.randomGuess.call_count == 0
            
        def it_returns_randomGuess_for_each_attempt_with_limit_one(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1"])
            result = brute.bruteMany(limit=1)
            assert result == -1
            assert brute.randomGuess.call_count == 1

        def it_returns_hash_for_each_attempt(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1", "wrong2", "wrong3"])
            result = brute.bruteMany(limit=3)
            assert result == -1
            assert brute.randomGuess.call_count == 3

        def it_randomGuess_for_each_attempt_with_limit_two(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1", "wrong2"])
            result = brute.bruteMany(limit=2)
            assert result == -1
            assert brute.randomGuess.call_count == 2

        def it_hashes_when_randomGuess_returns_correct_password(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1", "batman"])
            result = brute.bruteMany(limit=10)
            assert result > 0
            assert brute.randomGuess.call_count == 2

        def it_hashes_when_randomGuess_returns_incorrect_password(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1", "wrong2", "wrong3"])
            result = brute.bruteMany(limit=3)
            assert result == -1
            assert brute.randomGuess.call_count == 3

        def it_hashes_when_randomGuess_returns_incorrect_password_with_limit_one(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1"])
            result = brute.bruteMany(limit=1)
            assert result == -1
            assert brute.randomGuess.call_count == 1

        def it_refuses_to_hash_when_randomGuess_returns_incorrect_password_with_limit_zero(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1"])
            result = brute.bruteMany(limit=0)
            assert result == -1
            assert brute.randomGuess.call_count == 0

        def edge_case_limit_one(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1"])
            result = brute.bruteMany(limit=1)
            assert result == -1
            assert brute.randomGuess.call_count == 1

        def edge_case_limit_zero(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1"])
            result = brute.bruteMany(limit=0)
            assert result == -1
            assert brute.randomGuess.call_count == 0

        def edge_case_limit_negative(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1"])
            result = brute.bruteMany(limit=-5)
            assert result == -1
            assert brute.randomGuess.call_count == 0

        def edge_case_limit_large(mocker):
            brute = Brute("batman")
            mocker.patch.object(brute, "randomGuess", side_effect=["wrong1", "wrong2", "batman"])
            result = brute.bruteMany(limit=1000000)
            assert result > 0
            assert brute.randomGuess.call_count == 3
        