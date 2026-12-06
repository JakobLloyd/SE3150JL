"""
SE3150 PRACTICE EXAM - WHAT WE DID, WITH THE REAL CODE

This is a reference file for the practice exam (Battery, ExternalMonitor, MyDB).
Everything below is real, working code. In your repo it lives in two files:

    test_battery.py   <- SECTION 2 (unit tests with doubles)
    test_system.py    <- SECTION 3 (system tests, real files)

Here both are combined in one file so you can read them top to bottom.
This file is named practice_exam_guide.py (not test_*.py) so pytest does not
pick it up by accident. To run it against the starter, put it in the
practice-exam folder next to battery.py, external_monitor.py and mydb.py:

    python -m pytest practice_exam_guide.py --spec

Expected: 34 passed (18 unit + 16 system). I ran it against the starter.
Note: this version leaves out the duplicate it_reports_capacity_when_charged
(same check as it_gets_created_with_capacity), so a test_battery.py that
keeps it has one more test.

CONTENTS
    0. What the exam asked, and how we set up
    1. The starter code (what each file does)
    2. Part 1 - unit tests and test doubles   (test_battery.py)
    3. Part 2 - system tests                  (test_system.py)
    4. Part 3 - continuous integration
    5. Mistakes we hit and the fix for each
    6. Checklist
"""

import os
import pickle

import pytest

from battery import Battery
from external_monitor import ExternalMonitor
from mydb import MyDB


# =============================================================================
# 0. WHAT THE EXAM ASKED, AND HOW WE SET UP
# =============================================================================
#
# Part 1  Unit tests (pytest, pytest-describe, pytest-spec, pytest-mock) for
#         the Battery class in test_battery.py. No doubles for plain state
#         checks. Doubles for the ExternalMonitor calls in recharge and drain:
#         STUBS force outcomes, MOCKS verify the calls. Success AND failure.
# Part 2  System tests, modeled on your own test_mydb.py (real files, fixtures,
#         set the state first, clean up after). The instructor will try to
#         break the environment with foreign elements.
# Part 3  One GitHub Actions workflow with one job per test runner. Push it so
#         the results are visible on GitHub.
# Part 4  A written reflection (no code).
#
# SETUP WE DID
#   - Cloned the starter, then wanted a plain copy with no link to the teacher's
#     repo. Download ZIP is the clean way (the ZIP has no .git folder).
#   - Worked in the VS Code terminal (PowerShell) on Windows.
#   - Installed everything:
#         python -m pip install pytest pytest-describe pytest-spec pytest-mock
#   - Always run tests with:  python -m pytest --spec
#     (bare `pytest` was not recognized on this machine)
#   - Final folder: 3150\practice-exam inside the SE3150JL repo, submitted by
#     linking https://github.com/JakobLloyd/SE3150JL/tree/main/practice-exam
#
# GIT LESSONS FROM THE SETUP
#   - A cloned folder stays linked to its origin. `git remote -v` shows it.
#   - If you delete a folder's .git, git looks UP the folder tree and finds the
#     parent repo instead. `git rev-parse --show-toplevel` shows which repo.
#   - OneDrive can lock .git files, so deleting them may fail. Work outside
#     OneDrive when you can.
#   - Workflows only run from .github/workflows at the ROOT of the pushed repo.


# =============================================================================
# 1. THE STARTER CODE (what each file does)
# =============================================================================
#
# battery.py - class Battery(capacity, external_monitor=None)
#   getCapacity(), getCharge()   starts full (charge == capacity)
#   recharge(amount)
#       returns True and adds amount (capped at capacity) when amount > 0 AND
#       the battery is not full; otherwise returns False and changes nothing.
#       On success it calls external_monitor.notify_recharge(new_charge).
#   drain(amount)
#       returns True and subtracts amount (floored at 0) when amount > 0 AND
#       charge > 0; otherwise returns False and changes nothing.
#       On success it calls external_monitor.notify_drain(new_charge).
#   The monitor is optional; with no monitor nothing is notified.
#
# external_monitor.py - class ExternalMonitor(log_path="battery_events.log")
#   notify_drain(charge) / notify_recharge(charge) APPEND a line to a file:
#       "drain: 70"   or   "recharge: 100"
#   DEFAULT PATH is battery_events.log in the current folder. That is the
#   foreign-element trap: always pass your own path (tmp_path / "events.log").
#
# mydb.py - class MyDB(filename), a pickle-backed list of strings
#   __init__          creates an empty list file if the file does not exist
#   loadStrings()     returns the list from the file
#   saveStrings(arr)  replaces the list in the file
#   saveString(s)     loads, appends s, saves
#   .fname            the filename it was given
#
# .github/workflows/tests.yml came as a skeleton with only an `echo` step.


# =============================================================================
# 2. PART 1 - UNIT TESTS AND TEST DOUBLES   (this is test_battery.py)
# =============================================================================
#
# NAMING RULES (the bug we hit first):
#   blocks start with describe_, tests start with it_.
#   A block with any other name (test_x, get_x) runs as ONE test that passes
#   without running the it_ functions inside it.
#   Check: "collected N items" must equal the number of it_ tests you wrote.
#
# TEST DOUBLES RECAP
#   Mock(spec=ExternalMonitor)          fake monitor; spec= rejects methods that
#                                       do not exist on the real class
#   monitor.notify_x.return_value=None  STUB: forces what the double returns
#   monitor.notify_x.side_effect=Err    STUB: forces an exception
#   assert_called_once_with(80)         MOCK: verifies the interaction
#   assert_not_called()                 MOCK: verifies it did NOT happen
#   `mocker` is a pytest-mock fixture: just name it as a test parameter.
#   No `from pytest_mock import mocker` needed.

def describe_Battery():

    def describe_initializer():
        def it_gets_created_with_capacity():
            b = Battery(100)
            assert b.getCapacity() == 100

        def it_gets_created_with_a_charge():
            b = Battery(100)
            assert b.getCharge() == 100

    # Plain state checks: NO doubles here
    def describe_get_battery_functionality():
        def it_reports_capacity_when_empty():
            b = Battery(100)
            b.drain(100)
            assert b.getCapacity() == 100

        def it_recharges():
            b = Battery(100)
            b.drain(50)
            assert b.getCharge() == 50          # drain 50 from 100 leaves 50

            b.recharge(50)
            assert b.getCharge() == 100

        def it_does_not_recharge_past_capacity():
            b = Battery(100)
            b.drain(10)
            assert b.recharge(50) is True
            assert b.getCharge() == 100         # capped

        def it_refuses_to_recharge_a_full_battery():
            b = Battery(100)
            assert b.recharge(10) is False
            assert b.getCharge() == 100

        def it_refuses_to_recharge_zero_or_negative():
            b = Battery(100)
            b.drain(50)
            assert b.recharge(0) is False
            assert b.recharge(-5) is False
            assert b.getCharge() == 50

        def it_drains():
            b = Battery(100)
            assert b.drain(30) is True
            assert b.getCharge() == 70

        def it_does_not_drain_below_zero():
            b = Battery(100)
            assert b.drain(150) is True
            assert b.getCharge() == 0           # floored

        def it_refuses_to_drain_an_empty_battery():
            b = Battery(100)
            b.drain(100)
            assert b.drain(10) is False
            assert b.getCharge() == 0

        def it_refuses_to_drain_zero_or_negative():
            b = Battery(100)
            assert b.drain(0) is False
            assert b.drain(-5) is False
            assert b.getCharge() == 100

    # Doubles for the monitor: stubs force outcomes, mocks verify calls
    def describe_monitor_interaction():
        def it_calls_notify_on_recharge(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)       # test double
            monitor.notify_recharge.return_value = None       # stub
            b = Battery(100, monitor)
            b.drain(50)                                       # charge is now 50
            b.recharge(30)
            monitor.notify_recharge.assert_called_once_with(80)   # mock check

        def it_calls_notify_on_drain(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            monitor.notify_drain.return_value = None
            b = Battery(100, monitor)
            b.drain(50)
            monitor.notify_drain.assert_called_once_with(50)

        def it_does_not_notify_recharge_when_full(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            b = Battery(100, monitor)
            b.recharge(10)                                    # refused: full
            monitor.notify_recharge.assert_not_called()

        def it_does_not_notify_drain_when_empty(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            b = Battery(100, monitor)
            b.drain(100)
            monitor.notify_drain.reset_mock()                 # forget the first call
            b.drain(10)                                       # refused: empty
            monitor.notify_drain.assert_not_called()

        def it_does_not_notify_on_invalid_amounts(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            b = Battery(100, monitor)
            b.drain(0)
            b.drain(-5)
            b.recharge(0)
            b.recharge(-5)
            monitor.notify_drain.assert_not_called()
            monitor.notify_recharge.assert_not_called()

        def it_notifies_with_the_capped_charge(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            b = Battery(100, monitor)
            b.drain(10)
            b.recharge(50)
            monitor.notify_recharge.assert_called_once_with(100)   # capped, not 140

        # A stub that FORCES AN ERROR (shows a stub doing real work)
        def it_propagates_a_monitor_failure(mocker):
            monitor = mocker.Mock(spec=ExternalMonitor)
            monitor.notify_drain.side_effect = IOError("log unavailable")
            b = Battery(100, monitor)
            with pytest.raises(IOError):
                b.drain(10)


# =============================================================================
# 3. PART 2 - SYSTEM TESTS   (this is test_system.py)
# =============================================================================
#
# System test = REAL components, REAL files, NO mocks. If you reach for mocker
# you have drifted into a unit test (and the system job in CI does not even
# install pytest-mock).
#
# FIXTURES set the starting state. tmp_path (built into pytest) is a fresh
# unique folder per test, so there is no cleanup code to write and nothing
# foreign can be in it. A fixture can request another fixture by name.
#
# This file mirrors your old TestingSystems/test_mydb.py (same fixtures, same
# values: goofball.db, ["wackadoo", "test-o-matic"]) and adds a Battery +
# real ExternalMonitor section.

@pytest.fixture
def db_file(tmp_path):
    return tmp_path / "goofball.db"             # path only, file does not exist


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
    return tmp_path / "events.log"              # NEVER the default battery_events.log


def read_log(path):
    return path.read_text(encoding="utf-8").splitlines()


# --- MyDB: real pickle files --------------------------------------------------
# Verify by reading the REAL file back with pickle.load, not by trusting the
# object.

def describe_MyDB():

    def describe_initializer():
        def it_assigns_fname_attribute_value(db_file):
            db = MyDB(db_file)
            assert db.fname == db_file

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


# --- Battery + the REAL ExternalMonitor writing a REAL log file ---------------
# Compare with the unit tests: there the monitor was a fake and we checked the
# CALL. Here the monitor is real and we check the FILE it wrote.
#
# FOREIGN ELEMENT: the monitor appends to battery_events.log in the current
# folder by default. A stray or leftover log would corrupt a test that reads
# it. So every test passes its own path inside tmp_path.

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
        b.recharge(10)                           # refused: full
        b.drain(0)                               # refused: invalid
        assert not log_file.exists()

    def it_is_not_fooled_by_a_stray_log_in_the_working_folder(log_file, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "battery_events.log").write_text("drain: 999\n")   # the foreign file
        b = Battery(100, ExternalMonitor(log_file))
        b.drain(30)
        assert read_log(log_file) == ["drain: 70"]

    def it_leaves_nothing_in_the_project_folder(log_file):
        Battery(100, ExternalMonitor(log_file)).drain(5)
        assert not os.path.exists("battery_events.log")


# --- Manual cleanup pattern (when tmp_path is not enough) ---------------------
# Everything after `yield` runs even if the test fails. The squirrel server
# tests use this to terminate the server process.
#
#   @pytest.fixture
#   def something(tmp_path):
#       thing = start_something(tmp_path)
#       yield thing
#       thing.stop()
#
# Squirrel server fixture ideas (see your TestingSystems/test_squirrel_server_api.py):
#   - copy empty_squirrel_db.db into tmp_path (known empty state)
#   - SQUIRREL_SERVER_PORT=0 so it picks a free port, never 8080
#   - cwd=tmp_path so the server's files land in tmp_path
#   - terminate in a finally


# =============================================================================
# 4. PART 3 - CONTINUOUS INTEGRATION
# =============================================================================
#
# One workflow, ONE JOB per test runner. The system job installs no pytest-mock.
#
# WHERE: GitHub only runs workflows from .github/workflows at the ROOT of the
# repo you push. Our repo root was the 3150 folder (SE3150JL) and the code was
# in its practice-exam subfolder, so the file went at
#     3150\.github\workflows\practice-exam-tests.yml
# and the jobs use working-directory: practice-exam.
# (The starter's practice-exam\.github\workflows\tests.yml is NOT at the root,
# so GitHub never runs it. Leave it, delete it, or fill it in; it does not matter.)
#
# paths: makes it run only when practice-exam or this file changes.
# push: makes it run automatically. workflow_dispatch adds a manual Run button.

PRACTICE_EXAM_WORKFLOW = r'''
name: Practice Exam Tests

on:
  push:
    paths:
      - "practice-exam/**"
      - ".github/workflows/practice-exam-tests.yml"
  workflow_dispatch: {}

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: practice-exam
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        run: python -m pip install pytest pytest-describe pytest-spec pytest-mock

      - name: Run unit tests
        run: python -m pytest test_battery.py --spec

  system-tests:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: practice-exam
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        run: python -m pip install pytest pytest-describe pytest-spec

      - name: Run system tests
        run: python -m pytest test_system.py --spec
'''

# If the code is already at the repo root, delete the `defaults:` block and the
# `paths:` filter and edit .github/workflows/tests.yml in place (keep
# workflow_dispatch, add push:).
#
# Your earlier assignments used one file per suite (on: push + workflow_call)
# and an orchestrator calling each with `uses: ./.github/workflows/x.yml`.
# Either layout satisfies "one workflow, one job per runner".
#
# PUSH (run from the repo root; add files by name so you do not commit
# __pycache__, .pytest_cache, logs or .db files):
#
#   cd "C:\Users\jkbbl\OneDrive\Documents\Fall 2026 UT\3150"
#   git add .github/workflows/practice-exam-tests.yml practice-exam/battery.py practice-exam/external_monitor.py practice-exam/mydb.py practice-exam/test_battery.py practice-exam/test_system.py
#   git commit -m "Practice exam: unit tests, system tests, CI workflow"
#   git push
#
# VERIFY: github.com/JakobLloyd/SE3150JL -> Actions tab -> "Practice Exam Tests"
#   with unit-tests and system-tests both green. Click a job for the pytest
#   output. A private repo needs the instructor added as a collaborator.
#   Your other workflows (unit-tests.yml, system-tests.yml ...) also run on a
#   push to main; only the Practice Exam Tests run matters here.
#
# CHECK BEFORE PUSHING (optional): rehearse a job in a clean virtualenv.
#   python -m venv .testenv
#   .testenv\Scripts\Activate.ps1
#   python -m pip install pytest pytest-describe pytest-spec pytest-mock
#   python -m pytest test_battery.py --spec
# Delete the .testenv folder afterward and do not commit it.


# =============================================================================
# 5. MISTAKES WE HIT AND THE FIX FOR EACH
# =============================================================================
#
#   pytest : The term 'pytest' is not recognized
#       -> python -m pytest --spec
#
#   file or directory not found: test_system.py
#       -> the file was never created/saved in that folder. `ls` to check,
#          create it, Ctrl+S.
#
#   collected 4 items, but 7 tests written (spec output showed no individual
#   tests under two headings)
#       -> two blocks were named test_battery_initializer and
#          get_battery_functionality. They need the describe_ prefix. Until
#          then their it_ tests never ran and "passed".
#
#   it_recharges failed once its block actually ran
#       -> after drain(50) from 100 the charge is 50, not 100.
#
#   NameError: name 'ExternalMonitor' is not defined
#       -> add: from external_monitor import ExternalMonitor
#
#   mocker.patch.object(ExternalMonitor, 'notify_recharge') used as the monitor
#       -> that returns the patched METHOD's mock, not a monitor. Asserts passed
#          only by accident (a Mock invents any attribute). Use
#          mocker.Mock(spec=ExternalMonitor) and pass THAT into Battery.
#
#   from pytest_mock import mocker
#       -> not needed. mocker is a fixture; just name it as a parameter.
#
#   Test count said 17, real count was 15 (and 33 together)
#       -> count it_ functions and run the file; do not trust a number you
#          did not see pytest print.
#
#   Delete of .git failed / git showed the wrong remote
#       -> OneDrive lock; and git finds the parent repo when a folder has no
#          .git of its own. See section 0.
#
#   Pasting terminal output back into the terminal gave red parser errors
#       -> ignore; that was the paste, not your code.


# =============================================================================
# 6. CHECKLIST
# =============================================================================
#
#   [ ] python -m pytest --spec  -> all green
#   [ ] Unit tests: 18 here (add 1 if you keep the duplicate capacity test)
#   [ ] System tests: 16 (MyDB 10 + Battery with real monitor 6)
#   [ ] Together: 34 passed (35 if you kept the duplicate)
#   [ ] Always compare the collected N with the tests you wrote
#   [ ] Every block starts with describe_, every test with it_
#   [ ] Unit: plain asserts for state, Mock(spec=...) for the monitor,
#       success AND failure, stubs AND mocks
#   [ ] System: no mocks, tmp_path for every file, own log path, a stray-file test
#   [ ] `ls` after the run: no battery_events.log, no goofball.db in the folder
#   [ ] Workflow at the repo root, one job per runner
#   [ ] Pushed, Actions green, test_battery.py visible on GitHub
#
# HOW THIS MAPS TO THE FINAL
#   Battery + monitor injected into the class   ->  same-class methods patched
#                                                   with patch.object (see
#                                                   testing_guide.py, Pattern B)
#   MyDB pickle file in tmp_path                ->  christmas list pickle copied
#                                                   into tmp_path
#   battery_events.log default path             ->  any default filename or port
#   practice-exam subfolder + root workflow     ->  `final` folder + root workflow