import pickle
import shutil
from pathlib import Path

import pytest
from wishlist import WishList

EMPTY_COPY = Path(__file__).resolve().parent / "empty_wishlist.pkl"


@pytest.fixture
def db_file(tmp_path):
    return tmp_path / "gifts.pkl"


@pytest.fixture
def empty_db(db_file):
    shutil.copyfile(EMPTY_COPY, db_file)
    return WishList(db_file)


@pytest.fixture
def nonempty_db(db_file):
    with open(db_file, 'wb') as f:
        pickle.dump(["socks", "bike"], f)
    return WishList(db_file)


def describe_WishList():

    def describe_initializer():
        def it_assigns_the_filename(db_file):
            db = WishList(db_file)
            assert db.fname == db_file

        def it_creates_an_empty_list_if_the_file_does_not_exist(db_file):
            WishList(db_file)
            with open(db_file, 'rb') as f:
                assert pickle.load(f) == []

        def it_preserves_an_existing_list(nonempty_db, db_file):
            with open(db_file, 'rb') as f:
                assert pickle.load(f) == ["socks", "bike"]

        def it_uses_wishlist_pkl_in_the_current_folder_by_default(tmp_path, monkeypatch):
            monkeypatch.chdir(tmp_path)
            WishList()
            assert (tmp_path / "wishlist.pkl").exists()

    def describe_load_items():
        def it_returns_the_items_from_the_file(nonempty_db):
            assert nonempty_db.load_items() == ["socks", "bike"]

        def it_returns_an_empty_list_from_an_empty_database(empty_db):
            assert empty_db.load_items() == []

    def describe_save_items():
        def it_replaces_the_saved_list(nonempty_db, db_file):
            nonempty_db.save_items(["book"])
            with open(db_file, 'rb') as f:
                assert pickle.load(f) == ["book"]

    def describe_add_item():
        def it_adds_to_an_empty_list(empty_db, db_file):
            empty_db.add_item("lego")
            with open(db_file, 'rb') as f:
                assert pickle.load(f) == ["lego"]

        def it_adds_to_the_end_of_an_existing_list(nonempty_db, db_file):
            nonempty_db.add_item("lego")
            with open(db_file, 'rb') as f:
                assert pickle.load(f) == ["socks", "bike", "lego"]

        def it_allows_duplicates(nonempty_db):
            nonempty_db.add_item("socks")
            assert nonempty_db.load_items() == ["socks", "bike", "socks"]

        def it_persists_across_instances(nonempty_db, db_file):
            nonempty_db.add_item("lego")
            assert WishList(db_file).load_items() == ["socks", "bike", "lego"]

    def describe_remove_item():
        def it_removes_an_item(nonempty_db, db_file):
            assert nonempty_db.remove_item("bike") is True
            with open(db_file, 'rb') as f:
                assert pickle.load(f) == ["socks"]

        def it_returns_false_for_an_item_that_is_not_there(nonempty_db, db_file):
            assert nonempty_db.remove_item("car") is False
            with open(db_file, 'rb') as f:
                assert pickle.load(f) == ["socks", "bike"]

        def it_returns_false_on_an_empty_list(empty_db):
            assert empty_db.remove_item("socks") is False

        def it_removes_only_the_first_duplicate(nonempty_db):
            nonempty_db.add_item("socks")
            assert nonempty_db.remove_item("socks") is True
            assert nonempty_db.load_items() == ["bike", "socks"]

    def describe_foreign_elements():
        def it_ignores_a_stray_default_file_in_the_current_folder(db_file, tmp_path, monkeypatch):
            monkeypatch.chdir(tmp_path)
            with open("wishlist.pkl", 'wb') as f:
                pickle.dump(["FOREIGN"], f)
            db = WishList(db_file)
            db.add_item("mine")
            assert db.load_items() == ["mine"]