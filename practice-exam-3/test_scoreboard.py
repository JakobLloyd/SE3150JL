import pickle
import shutil
from pathlib import Path

import pytest
from scoreboard import ScoreBoard

EMPTY_COPY = Path(__file__).resolve().parent / "empty_scores.pkl"


@pytest.fixture
def db_file(tmp_path):
    return tmp_path / "scores.pkl"


@pytest.fixture
def empty_db(db_file):
    shutil.copyfile(EMPTY_COPY, db_file)
    return ScoreBoard(db_file)


@pytest.fixture
def nonempty_db(db_file):
    with open(db_file, 'wb') as f:
        pickle.dump({"ann": 50, "cat": 70, "bob": 70}, f)   # cat is stored BEFORE bob on purpose
    return ScoreBoard(db_file)


def contents(path):
    with open(path, 'rb') as f:
        return pickle.load(f)


def describe_ScoreBoard():

    def describe_initializer():
        def it_assigns_the_filename(db_file):
            assert ScoreBoard(db_file).fname == db_file

        def it_creates_an_empty_table_if_the_file_does_not_exist(db_file):
            ScoreBoard(db_file)
            assert contents(db_file) == {}

        def it_preserves_an_existing_table(nonempty_db, db_file):
            assert contents(db_file) == {"ann": 50, "bob": 70, "cat": 70}

        def it_uses_scores_pkl_in_the_current_folder_by_default(tmp_path, monkeypatch):
            monkeypatch.chdir(tmp_path)
            ScoreBoard()
            assert (tmp_path / "scores.pkl").exists()

    def describe_load_scores():
        def it_returns_the_scores_from_the_file(nonempty_db):
            assert nonempty_db.load_scores() == {"ann": 50, "bob": 70, "cat": 70}

        def it_returns_an_empty_dict_from_an_empty_table(empty_db):
            assert empty_db.load_scores() == {}

    def describe_save_scores():
        def it_replaces_the_saved_scores(nonempty_db, db_file):
            nonempty_db.save_scores({"zed": 1})
            assert contents(db_file) == {"zed": 1}

    def describe_record():
        def it_records_a_first_score(empty_db, db_file):
            assert empty_db.record("ann", 50) is True
            assert contents(db_file) == {"ann": 50}

        def it_records_a_higher_score(nonempty_db, db_file):
            assert nonempty_db.record("ann", 90) is True
            assert contents(db_file)["ann"] == 90

        def it_refuses_a_lower_score(nonempty_db, db_file):
            assert nonempty_db.record("ann", 40) is False
            assert contents(db_file) == {"ann": 50, "bob": 70, "cat": 70}

        def it_refuses_an_equal_score(nonempty_db, db_file):
            assert nonempty_db.record("ann", 50) is False
            assert contents(db_file)["ann"] == 50

        def it_accepts_a_score_of_zero_for_a_new_player(empty_db, db_file):
            assert empty_db.record("ann", 0) is True
            assert contents(db_file) == {"ann": 0}

        def it_persists_across_instances(nonempty_db, db_file):
            nonempty_db.record("dan", 10)
            assert ScoreBoard(db_file).best("dan") == 10

    def describe_best():
        def it_returns_the_best_score(nonempty_db):
            assert nonempty_db.best("bob") == 70

        def it_returns_none_for_an_unknown_player(nonempty_db):
            assert nonempty_db.best("zed") is None

        def it_returns_zero_not_none_for_a_zero_score(empty_db):
            empty_db.record("ann", 0)
            assert empty_db.best("ann") == 0

    def describe_top():
        def it_returns_the_best_players_first(nonempty_db):
            assert nonempty_db.top(3) == [("bob", 70), ("cat", 70), ("ann", 50)]

        def it_breaks_ties_by_name(nonempty_db):
            assert nonempty_db.top(2) == [("bob", 70), ("cat", 70)]

        def it_returns_everyone_when_n_is_larger_than_the_table(nonempty_db):
            assert len(nonempty_db.top(10)) == 3

        def it_returns_nothing_for_zero(nonempty_db):
            assert nonempty_db.top(0) == []

        def it_returns_nothing_for_a_negative_n(nonempty_db):
            assert nonempty_db.top(-1) == []

        def it_returns_an_empty_list_for_an_empty_table(empty_db):
            assert empty_db.top(5) == []

    def describe_foreign_elements():
        def it_ignores_a_stray_default_file_in_the_current_folder(db_file, tmp_path, monkeypatch):
            monkeypatch.chdir(tmp_path)
            with open("scores.pkl", 'wb') as f:
                pickle.dump({"FOREIGN": 999}, f)
            board = ScoreBoard(tmp_path / "mine.pkl")
            board.record("ann", 5)
            assert board.load_scores() == {"ann": 5}
