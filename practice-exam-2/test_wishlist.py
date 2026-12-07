import os
import pickle

import pytest
from wishlist import WishList

@pytest.fixture
def wishlist_file(tmp_path):
    return tmp_path / "wishlist.pkl"

@pytest.fixture
def empty_wishlist(wishlist_file):
    with open(wishlist_file, "wb") as f:
        pickle.dump([], f)
    return WishList(wishlist_file)

@pytest.fixture
def nonempty_wishlist(wishlist_file):
    with open(wishlist_file, "wb") as f:
        pickle.dump(["socks", "bike"], f)
    return WishList(wishlist_file)

@pytest.fixture
def log_file(tmp_path):
    return tmp_path / "events.log" 

def read_log(path):
    return path.read_text(encoding="utf-8").splitlines()

def describe_WishList():
    def describe_initializer():
        def it_creates_an_empty_wishlist_if_it_does_not_exist(wishlist_file):
            WishList(wishlist_file)
            with open(wishlist_file, "rb") as f:
                assert pickle.load(f) == []

        def it_preserves_an_existing_wishlist(nonempty_wishlist, wishlist_file):
            with open(wishlist_file, "rb") as f:
                assert pickle.load(f) == ["socks", "bike"]

        def describe_load_items():
            def it_returns_the_items_from_the_file(nonempty_wishlist):
                assert nonempty_wishlist.load_items() == ["socks", "bike"]

            def it_returns_an_empty_list_from_an_empty_wishlist(empty_wishlist):
                assert empty_wishlist.load_items() == []

    def describe_save_items():
        def it_replaces_the_persisted_list(nonempty_wishlist, wishlist_file):
            nonempty_wishlist.save_items(["hat", "gloves"])
            with open(wishlist_file, "rb") as f:
                assert pickle.load(f) == ["hat", "gloves"]

        def it_can_clear_the_list(nonempty_wishlist, wishlist_file):
            nonempty_wishlist.save_items([])
            assert WishList(wishlist_file).load_items() == []

    def describe_add_item():
        def it_adds_an_item_to_the_wishlist(empty_wishlist):
            empty_wishlist.add_item("hat")
            assert empty_wishlist.load_items() == ["hat"]

        def it_adds_multiple_items_to_the_wishlist(empty_wishlist):
            empty_wishlist.add_item("hat")
            empty_wishlist.add_item("gloves")
            assert empty_wishlist.load_items() == ["hat", "gloves"]

    def describe_remove_item():
        def it_removes_an_item_from_the_wishlist(nonempty_wishlist):
            result = nonempty_wishlist.remove_item("socks")
            assert result is True
            assert nonempty_wishlist.load_items() == ["bike"]

        def it_returns_false_if_the_item_is_not_in_the_wishlist(nonempty_wishlist):
            result = nonempty_wishlist.remove_item("hat")
            assert result is False
            assert nonempty_wishlist.load_items() == ["socks", "bike"]

    def describe_load_items():
        def it_returns_the_items_from_the_file(nonempty_wishlist):
            assert nonempty_wishlist.load_items() == ["socks", "bike"]

        def it_returns_an_empty_list_from_an_empty_wishlist(empty_wishlist):
            assert empty_wishlist.load_items() == []

    def describe_save_items():
        def it_replaces_the_persisted_list(nonempty_wishlist, wishlist_file):
            nonempty_wishlist.save_items(["hat", "gloves"])
            with open(wishlist_file, "rb") as f:
                assert pickle.load(f) == ["hat", "gloves"]

        def it_can_clear_the_list(nonempty_wishlist, wishlist_file):
            nonempty_wishlist.save_items([])
            assert WishList(wishlist_file).load_items() == []