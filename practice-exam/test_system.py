import os
import pickle

import pytest

from battery import Battery
from external_monitor import ExternalMonitor
from mydb import MyDB


@pytest.fixture
def db_file(tmp_path):
    return tmp_path / "goofball.db"


@pytest.fixture
def empty_db(db_file):
    with open(db_file, "wb") as f:
        pickle.dump([], f)
    return MyDB(db_file)


@pytest.fixture
def nonempty_db(db_file):
    with open(db_file, "wb") as f:
        pickle.dump(["wackadoo", "test-o-matic"], f)
    return MyDB(db_file)


@pytest.fixture
def log_file(tmp_path):
    return tmp_path / "events.log"


def read_log(path):
    return path.read_text(encoding="utf-8").splitlines()


def describe_MyDB():

    def describe_initializer():
        def it_creates_an_empty_database_if_it_does_not_exist(db_file):
            MyDB(db_file)
            with open(db_file, "rb") as f:
                assert pickle.load(f) == []

        def it_preserves_an_existing_database(nonempty_db, db_file):
            with open(db_file, "rb") as f:
                assert pickle.load(f) == ["wackadoo", "test-o-matic"]

    def describe_loadStrings():
        def it_returns_the_strings_from_the_file(nonempty_db):
            assert nonempty_db.loadStrings() == ["wackadoo", "test-o-matic"]

        def it_returns_an_empty_list_from_an_empty_database(empty_db):
            assert empty_db.loadStrings() == []

    def describe_saveStrings():
        def it_replaces_the_persisted_list(nonempty_db, db_file):
            nonempty_db.saveStrings(["one", "two"])
            with open(db_file, "rb") as f:
                assert pickle.load(f) == ["one", "two"]

        def it_can_clear_the_list(nonempty_db, db_file):
            nonempty_db.saveStrings([])
            assert MyDB(db_file).loadStrings() == []

    def describe_saveString():
        def it_appends_to_an_empty_list(empty_db, db_file):
            empty_db.saveString("first entry")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == ["first entry"]

        def it_appends_to_the_existing_list(nonempty_db, db_file):
            nonempty_db.saveString("new entry")
            with open(db_file, "rb") as f:
                assert pickle.load(f) == ["wackadoo", "test-o-matic", "new entry"]

        def it_persists_across_instances(nonempty_db, db_file):
            nonempty_db.saveString("third")
            assert MyDB(db_file).loadStrings() == ["wackadoo", "test-o-matic", "third"]


def describe_battery_with_real_monitor():

    def it_logs_a_drain(log_file):
        b = Battery(100, ExternalMonitor(log_file))
        b.drain(30)
        assert read_log(log_file) == ["drain: 70"]

    def it_logs_a_recharge_with_the_capped_charge(log_file):
        b = Battery(100, ExternalMonitor(log_file))
        b.drain(10)
        b.recharge(50)
        assert read_log(log_file) == ["drain: 90", "recharge: 100"]

    def it_logs_events_in_order(log_file):
        b = Battery(100, ExternalMonitor(log_file))
        b.drain(60)
        b.recharge(20)
        b.drain(100)
        assert read_log(log_file) == ["drain: 40", "recharge: 60", "drain: 0"]

    def it_does_not_create_a_log_when_nothing_happens(log_file):
        b = Battery(100, ExternalMonitor(log_file))
        b.recharge(10)
        b.drain(0)
        assert not log_file.exists()

    def it_is_not_fooled_by_a_stray_log_in_the_working_folder(log_file, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "battery_events.log").write_text("drain: 999\n")
        b = Battery(100, ExternalMonitor(log_file))
        b.drain(30)
        assert read_log(log_file) == ["drain: 70"]

    def it_leaves_nothing_in_the_project_folder(log_file):
        Battery(100, ExternalMonitor(log_file)).drain(5)
        assert not os.path.exists("battery_events.log")