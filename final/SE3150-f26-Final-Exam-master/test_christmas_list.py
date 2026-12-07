import os
import pickle

import pytest

from christmas_list import ChristmasList

@pytest.fixture
def db_file(tmp_path):
    return tmp_path / "gifts.pkl"

@pytest.fixture
def empty_db(db_file):
    with open(db_file, "wb") as f:
        pickle.dump([], f)
    return ChristmasList(db_file)

@pytest.fixture
def nonempty_db(db_file):
    with open(db_file, "wb") as f:
        pickle.dump([{"name": "socks", "purchased": False},
                     {"name": "bike", "purchased": True}], f)
    return ChristmasList(db_file)

@pytest.fixture
def log_file(tmp_path):
    return tmp_path / "events.log"

@pytest.fixture
def read_log(log_file):
    def _read_log():
        return log_file.read_text(encoding="utf-8").splitlines()
    return _read_log

def describe_ChristmasList():
    def describe_initializer():
        def it_assigns_the_filename(db_file):
            db = ChristmasList(db_file)
            assert db.fname == db_file

        def it_creates_an_empty_list_if_the_file_does_not_exist(db_file):
            ChristmasList(db_file)
            with open(db_file, "rb") as f:
                assert pickle.load(f) == []

        def it_preserves_an_existing_list(nonempty_db, db_file):
            with open(db_file, "rb") as f:
                assert pickle.load(f) == [{"name": "socks", "purchased": False},
                                           {"name": "bike", "purchased": True}]

        def it_requires_a_filename_argument():
            with pytest.raises(TypeError):
                ChristmasList()

    def describe_loadItems():
        def it_returns_the_items_from_the_file(nonempty_db):
            assert nonempty_db.loadItems() == [{"name": "socks", "purchased": False},
                                               {"name": "bike", "purchased": True}]

        def it_returns_an_empty_list_from_an_empty_database(empty_db):
            assert empty_db.loadItems() == []

    def describe_saveItems():
        def it_replaces_the_saved_list(nonempty_db, db_file):
            nonempty_db.saveItems([{"name": "book", "purchased": False}])
            with open(db_file, "rb") as f:
                assert pickle.load(f) == [{"name": "book", "purchased": False}]

    def describe_add():
        def it_adds_an_item_to_the_list(empty_db, db_file):
            empty_db.add("book")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == [{"name": "book", "purchased": False}]

        def it_adds_multiple_items_to_the_list(empty_db, db_file):
            empty_db.add("book")
            empty_db.add("game")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == [{"name": "book", "purchased": False},
                                           {"name": "game", "purchased": False}]

        def it_adds_an_item_to_a_nonempty_list(nonempty_db, db_file):
            nonempty_db.add("book")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == [{"name": "socks", "purchased": False},
                                           {"name": "bike", "purchased": True},
                                           {"name": "book", "purchased": False}]

        def it_adds_multiple_items_to_a_nonempty_list(nonempty_db, db_file):
            nonempty_db.add("book")
            nonempty_db.add("game")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == [{"name": "socks", "purchased": False},
                                           {"name": "bike", "purchased": True},
                                           {"name": "book", "purchased": False},
                                           {"name": "game", "purchased": False}]

    def describe_check_off():
        def it_marks_an_item_as_purchased(nonempty_db, db_file):
            nonempty_db.check_off("socks")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == [{"name": "socks", "purchased": True},
                                           {"name": "bike", "purchased": True}]

        def it_does_not_change_other_items(nonempty_db, db_file):
            nonempty_db.check_off("socks")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == [{"name": "socks", "purchased": True},
                                           {"name": "bike", "purchased": True}]

    def describe_remove():
        def it_removes_an_item_from_the_list(nonempty_db, db_file):
            nonempty_db.remove("socks")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == [{"name": "bike", "purchased": True}]

        def it_does_not_remove_other_items(nonempty_db, db_file):
            nonempty_db.remove("socks")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == [{"name": "bike", "purchased": True}]

        def it_does_nothing_if_the_item_is_not_in_the_list(nonempty_db, db_file):
            nonempty_db.remove("book")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == [{"name": "socks", "purchased": False},
                                           {"name": "bike", "purchased": True}]

        def it_does_nothing_if_the_list_is_empty(empty_db, db_file):
            empty_db.remove("socks")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == []

    def describe_print_list():
        def it_prints_the_list_with_marks(capsys, nonempty_db):
            nonempty_db.print_list()
            captured = capsys.readouterr()
            assert captured.out == "[_] socks\n[x] bike\n"

        def it_prints_an_empty_list(capsys, empty_db):
            empty_db.print_list()
            captured = capsys.readouterr()
            assert captured.out == ""

    