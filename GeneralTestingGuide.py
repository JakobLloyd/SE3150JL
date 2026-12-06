"""
SE3150 FINAL - TESTING GUIDE (general purpose)

THIS FILE IS NOTES, NOT A PROGRAM. Do not run it and do not put it in a folder
pytest will scan. Open it to read, and copy pieces into your own files.
Your editor may underline the placeholder imports below; that is expected.

PLACEHOLDERS (swap in the real names from the exam):
    module.py / MyClass   the program under test and its class
    Helper                a collaborator object that MyClass calls
    Store                 a class that saves data to a file (pickle, json...)
    server.py             a program that runs as a server
    test_unit.py          your unit test file
    test_system.py        your system test file

CONTENTS
    0. Get the starter files / final submission layout
    1. Install and run
    2. Read the code first
    3. Unit tests with doubles
    4. System tests (real files, no mocks)
    5. Foreign-element checklist
    6. Continuous integration (GitHub Actions)
    7. Troubleshooting
    8. Final checklist and exam-day tips
"""

import os
import pickle
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from module import MyClass      # placeholder
from helper import Helper       # placeholder
from store import Store         # placeholder

PROJECT_DIR = Path(__file__).resolve().parent


# =============================================================================
# 0. GET THE STARTER FILES / FINAL SUBMISSION LAYOUT
# =============================================================================
#
# Practice exam way (plain files, no git link):
#   Open the exam's GitHub page -> green Code button -> Download ZIP ->
#   Extract All -> move the folder where you keep class work ->
#   Open it in VS Code (File > Open Folder) -> work in the VS Code terminal
#
# FINAL way (the instructor cannot grade it any other way):
#   1. Clone the starter OUTSIDE your class repo:
#        git clone https://github.com/se3150/SE3150-f26-final.git
#      (the link in the outline ends in /settings; that is the settings page,
#       the clone URL is the one above)
#   2. COPY its files (not the .git folder) into a NEW folder named `final`
#      inside your own class repo. robocopy skips .git for you:
#        robocopy <clone-folder> "<your-class-repo>\final" /E /XD .git
#   3. Work inside `final`. Put test_unit.py / test_system.py (or test_brute.py
#      and whatever the instructor names them) in there.
#   4. The workflow goes in your repo's ROOT .github/workflows (see section 6).
#      A .github folder inside `final` will NOT run.
#   5. Push, then ALSO pass off your solution with the instructor before leaving.
#
# Cloning links a folder to a repo. Avoid cloning inside OneDrive or inside
# another repo (OneDrive can lock .git files, and git finds the wrong repo).
# Check where git thinks you are:
#   git remote -v
#   git rev-parse --show-toplevel


# =============================================================================
# 1. INSTALL AND RUN
# =============================================================================
#
#   python -m pip install pytest pytest-describe pytest-spec pytest-mock
#   python -m pytest --spec                    # all tests
#   python -m pytest test_unit.py --spec       # one file
#   python -m pytest test_system.py::describe_X::it_y   # one test
#
# Use `python -m pytest`, not bare `pytest`. Bare pytest is often not on the
# PATH on Windows.


# =============================================================================
# 2. READ THE CODE FIRST (about 5 minutes)
# =============================================================================
#
# For each class or function, write down:
#
#   What state does it hold or change? (attributes, files, rows)
#       -> unit asserts, system checks
#   What can it return, and when does it return failure values?
#       (False, None, exception)  -> success and failure tests
#   What other objects or methods does it call? (helper, logger, hash, random)
#       -> those become DOUBLES in unit tests
#   What does it touch outside Python? (files, database, network, subprocess,
#       environment variables, time, random)
#       -> those become FIXTURES in system tests
#   Does it use DEFAULT paths, names or ports? ("x.log", "test.db", port 8080)
#       -> the thing the instructor will break. Override it in your tests.
#   What are the boundaries? (0, negative, empty, full, over the limit)
#       -> boundary tests
#
# Run any provided "use_..." script so you see how the program is really used.


# =============================================================================
# 3. UNIT TESTS WITH DOUBLES (pytest-describe + pytest-mock)
# =============================================================================
#
# NAMING RULES (the most common mistake)
#   Blocks must start with describe_. Tests must start with it_.
#   A block named anything else (test_x, get_x) runs as ONE test that passes
#   without running the it_ functions inside it. Always check that
#   "collected N items" matches the number of tests you wrote.
#   Files must be named test_*.py.
#
# TEST NAMES FIRST: for every method write these, then fill them in:
#   - success path: state changes correctly, returns the success value
#   - each failure path: state unchanged, returns the failure value
#   - each boundary: just inside, exactly at, just outside
#   - edge cases: empty input, one item, zero tries/length, first and last
#     attempt matching, nothing matching
#   - every collaborator call: called with the right arguments
#   - failure paths: collaborator NOT called
#   - collaborator misbehaving: side_effect + pytest.raises


def describe_MyClass():

    def describe_method_name():

        # Plain state checks: NO doubles
        def it_succeeds():
            obj = MyClass(100)
            assert obj.method_name(30) is True
            assert obj.get_value() == 70

        def it_fails_on_zero():
            obj = MyClass(100)
            assert obj.method_name(0) is False
            assert obj.get_value() == 100


# --- Pattern A: the collaborator is PASSED IN ---------------------------------
#
# Use when the class takes the other object in its constructor.

def describe_with_an_injected_helper():

    def it_notifies_the_helper(mocker):                   # mocker: just name it
        helper = mocker.Mock(spec=Helper)                 # spec= rejects methods that do not exist
        helper.notify.return_value = None                 # STUB: forces what the double returns
        obj = MyClass(100, helper)
        obj.method_name(50)
        helper.notify.assert_called_once_with(50)         # MOCK: verifies the interaction

    def it_does_not_notify_on_failure(mocker):
        helper = mocker.Mock(spec=Helper)
        obj = MyClass(100, helper)
        obj.method_name(0)                                # a failure path
        helper.notify.assert_not_called()

    def it_propagates_a_helper_error(mocker):
        helper = mocker.Mock(spec=Helper)
        helper.notify.side_effect = IOError("unavailable")   # STUB: forces an error
        obj = MyClass(100, helper)
        with pytest.raises(IOError):
            obj.method_name(10)


# --- Pattern B: the "collaborator" is a METHOD ON THE SAME CLASS --------------
#
# Use when the class calls its own methods (example: a bruteMany that calls
# self.hash and self.randomGuess). There is nothing to inject, so patch the
# methods on the object (or on the class) with patch.object.
#
# - side_effect with a LIST gives a different value on each call
#   (this is how you control a random guesser)
# - side_effect with a function lets you decide the result from the argument
# - patch where it is used; do NOT patch a library like hashlib directly if
#   the instructions say not to; patch the class's own wrapper method instead

def describe_with_methods_on_the_same_class():

    def it_stops_at_the_matching_guess(mocker):
        obj = MyClass(100)
        mocker.patch.object(obj, "random_guess", side_effect=["x", "y", "z"])        # stub
        mocker.patch.object(obj, "hash", side_effect=lambda s: "HIT" if s == "y" else "no")
        assert obj.many("HIT", 5) == "y"
        assert obj.random_guess.call_count == 2           # mock: stopped on the 2nd guess

    def it_returns_none_when_nothing_matches(mocker):
        obj = MyClass(100)
        guess = mocker.patch.object(obj, "random_guess", return_value="q")
        mocker.patch.object(obj, "hash", return_value="no")
        assert obj.many("HIT", 3) is None
        assert guess.call_count == 3

    def it_can_patch_the_class_instead(mocker):
        mocker.patch.object(MyClass, "random_guess", return_value="a")
        h = mocker.patch.object(MyClass, "hash", return_value="HIT")
        assert MyClass(100).many("HIT", 4) == "a"
        h.assert_called_once_with("a")


# --- Other patching notes -----------------------------------------------------
#   Patch a name where it is USED:  mocker.patch("module.Helper")
#   A function called as os.path.isfile(...) inside module:
#       mocker.patch("module.os.path.isfile")
#   If a whole class is replaced, configure its INSTANCE:
#       mock_cls = mocker.patch("module.Helper")
#       mock_cls.return_value.method.return_value = x
#
#   Cheat sheet:
#     force a return value   thing.method.return_value = x
#     different each call    thing.method.side_effect = [a, b, c]
#     force an error         thing.method.side_effect = IOError("msg")
#     was called             assert_called_once_with(args) / assert_called_once()
#     how many times         thing.method.call_count == n
#     was not called         assert_not_called()
#
# MISTAKES TO AVOID
#   - forgetting to import the class you pass to Mock(spec=...) -> NameError
#   - mocker.patch.object(Helper, "notify") RETURNS the patched method's mock,
#     it is not a Helper. Do not pass that into your class as if it were one.
#   - a Mock without spec= invents any attribute you ask for, so wrong asserts
#     can pass by accident
#   - wrong expected value after a state change: work it out by hand first


# =============================================================================
# 4. SYSTEM TESTS (REAL FILES, NO MOCKS)
# =============================================================================
#
# A system test uses the real components together and checks the real result.
# If you are using mocker, you have drifted into a unit test.
# In every pattern: YOU create the starting state, YOU pass in your own
# location, and you check the real result by reading it back directly.
#
# tmp_path is a fresh unique folder per test, so there are no leftovers and no
# collisions. A fixture can request another fixture by naming it as a parameter.

# --- File-based (pickle, json, csv, text, log) --------------------------------

@pytest.fixture
def data_file(tmp_path):
    return tmp_path / "data.db"                  # path only, file does not exist


@pytest.fixture
def empty_store(data_file):
    with open(data_file, "wb") as f:
        pickle.dump([], f)                       # check what "empty" really is first
    return Store(data_file)


@pytest.fixture
def seeded_store(data_file):
    with open(data_file, "wb") as f:
        pickle.dump(["first", "second"], f)
    return Store(data_file)


def describe_add():
    def it_appends_to_the_existing_list(seeded_store, data_file):
        seeded_store.add("new entry")
        with open(data_file, "rb") as f:
            assert pickle.load(f) == ["first", "second", "new entry"]

    def it_persists_across_instances(seeded_store, data_file):
        seeded_store.add("third")
        assert Store(data_file).load() == ["first", "second", "third"]


# --- Starting from a PROVIDED empty file (the "copy the empty .pkl" hint) -----
#
# 1. The moment you get the starter, copy the empty file somewhere safe and
#    commit the copy, e.g. empty_list.pkl. Anything you run can change the
#    original, and the instructor may change it too.
# 2. Load it once to see what "empty" really is:
#        python -c "import pickle; print(repr(pickle.load(open('empty_list.pkl','rb'))))"
# 3. Every test copies it into its own tmp_path:

EMPTY_COPY = PROJECT_DIR / "empty_list.pkl"      # your saved pristine copy


@pytest.fixture
def pkl_file(tmp_path):
    target = tmp_path / "list.pkl"
    shutil.copyfile(EMPTY_COPY, target)
    return target

# Then find out how the app picks its file:
#   - takes a filename argument      -> pass your tmp_path file
#   - hardcoded name in the cwd      -> monkeypatch.chdir(tmp_path) (in-process)
#                                       or cwd=tmp_path (subprocess)
# Write a tiny script yourself to see how the app is meant to be called.


# --- SQLite or another database -----------------------------------------------

@pytest.fixture
def conn(tmp_path):
    c = sqlite3.connect(tmp_path / "test.db")
    c.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
    c.execute("INSERT INTO items (name) VALUES ('seed')")
    c.commit()
    yield c                                      # test runs here
    c.close()                                    # cleanup runs even if the test fails

# If the program comes with an empty template db, shutil.copyfile it into
# tmp_path and run the program with cwd=tmp_path.


# --- Command-line program or script -------------------------------------------

def describe_command_line_program():
    def it_writes_to_the_file_we_chose(tmp_path):
        env = os.environ.copy()
        env["TOOL_FILE"] = str(tmp_path / "out.txt")  # whatever variable the program reads
        result = subprocess.run(
            [sys.executable, str(PROJECT_DIR / "tool.py"), "arg"],
            cwd=str(tmp_path), env=env,
            capture_output=True, text=True, timeout=10,
        )
        assert result.returncode == 0
        assert result.stdout == "..."
        assert (tmp_path / "out.txt").exists()
        # pass paths by argument or environment variable so nothing lands
        # in the project folder


# --- Manual cleanup with yield ------------------------------------------------
# Everything after `yield` runs even if the test fails.

@pytest.fixture
def scratch_dir(tmp_path):
    d = tmp_path / "scratch"
    d.mkdir()
    yield d                                      # test runs here
    # cleanup code goes here


# --- A running server ---------------------------------------------------------
# Read server.py first: find the REAL environment variable name for the port and
# what it prints at startup. SERVER_PORT and the rsplit parsing are placeholders.

@pytest.fixture(autouse=True)
def run_server(tmp_path):
    db_path = tmp_path / "data.db"
    shutil.copyfile(PROJECT_DIR / "empty_template.db", db_path)   # known empty state
    env = os.environ.copy()
    env["SERVER_PORT"] = "0"                     # free port, never the default
    proc = subprocess.Popen(
        [sys.executable, str(PROJECT_DIR / "server.py")],
        cwd=str(tmp_path), env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    try:
        startup_line = proc.stdout.readline().strip()
        port = int(startup_line.rsplit(":", 1)[1])
        yield port
    finally:
        if proc.poll() is None:
            proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        proc.stdout.close()

# Then talk to it with http.client:
#     import http.client
#     conn = http.client.HTTPConnection("127.0.0.1", port)
#     conn.request("GET", "/path")
#     response = conn.getresponse()
#     body = response.read().decode()


# --- Environment variables and time -------------------------------------------
#   monkeypatch.setenv("NAME", "value")      undone automatically after the test
#   Time or randomness: pass them in if the code allows. If not, this is the one
#   place patching is acceptable in a system test.


# =============================================================================
# 5. FOREIGN-ELEMENT CHECKLIST (the instructor will try to break your tests)
# =============================================================================
#
#   [ ] No hardcoded filenames in the working folder. Use tmp_path.
#   [ ] No hardcoded ports. Use port 0 or an environment variable.
#   [ ] cwd=tmp_path for subprocesses that create files.
#   [ ] Never assume a file or database is empty. Create the state you need.
#   [ ] Does the code write to a DEFAULT file in the current folder?
#       Pass your own path in.
#   [ ] Terminate anything you start, in a finally.
#   [ ] A test that plants a stray file with the default name and proves it
#       does not matter (example below).
#   [ ] Is anything already running on the port you use?
#   [ ] Does each test pass alone? (run one by its path)
#   [ ] After the run, `ls`: any stray files in the project folder?
#   [ ] No mocks, and no pytest-mock in the system workflow install.

def describe_foreign_elements():
    def it_ignores_a_stray_file_with_the_default_name(data_file, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "default_name.db").write_bytes(b"FOREIGN")    # planted by "the instructor"
        store = Store(data_file)
        store.add("mine")
        assert Store(data_file).load() == ["mine"]

    def it_leaves_nothing_in_the_project_folder(data_file):
        Store(data_file).add("x")
        assert not os.path.exists("default_name.db")


# =============================================================================
# 6. CONTINUOUS INTEGRATION (GitHub Actions)
# =============================================================================
#
# Where it goes: .github/workflows/<name>.yml at the ROOT of the repo you push.
# GitHub ignores workflows anywhere else.
#
# Requirement: ONE workflow, ONE JOB per test runner (two jobs).
# Change only: the folder name, the test file names, the install lines.
# The unit job needs pytest-mock; the system job does not.
#
# VARIANT A (the final): your code is in the `final` folder of your class repo.
# Save as <repo root>/.github/workflows/final-tests.yml

WORKFLOW_FOR_SUBFOLDER = r'''
name: Final Tests

on:
  push:
    paths:
      - "final/**"
      - ".github/workflows/final-tests.yml"
  workflow_dispatch: {}

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: final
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
        run: python -m pytest test_unit.py --spec

  system-tests:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: final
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

# VARIANT B: code already at the repo root (like a starter tests.yml).
# Edit .github/workflows/tests.yml in place: delete the `defaults:` block and
# the `paths:` filter from the YAML above, keep workflow_dispatch, and keep
# (or add) `push:` so it runs automatically.
#
# YAML rules: spaces, never tabs. Indentation matters.
#
# Alternative layout from your earlier assignments: one file per suite
# (on: push and workflow_call) plus an orchestrator that calls each with
#     uses: ./.github/workflows/x.yml
#
# PUSH (run from the repo root; add files by name so you do not commit
# __pycache__, .pytest_cache, .log or .db files):
#
#   git status
#   git add final/test_unit.py final/test_system.py .github/workflows/final-tests.yml
#   git commit -m "message"
#   git push
#
# VERIFY: repo page -> Actions tab -> the run shows both jobs green.
#   Click a job to see the pytest output; expand a red step to see the error.
#   "Re-run jobs" retries; "Run workflow" triggers it manually.
#   Also confirm your test files are visible on the Code tab.
#
# Other workflows in your repo also run on push. Only look at the one you made.


# =============================================================================
# 7. TROUBLESHOOTING
# =============================================================================
#
#   pytest not recognized                  -> use python -m pytest
#   file or directory not found: test_x.py -> file missing or in another folder; run ls
#   collected 0 items                      -> not named test_*.py, no describe_/it_
#                                             names, or the file is not saved
#   collected count lower than expected    -> a block is missing the describe_ prefix
#   NameError in a test                    -> missing import
#   red parser errors after pasting output -> you pasted terminal output back into
#                                             the terminal; ignore it
#   delete of .git fails                   -> OneDrive is locking it; retry or work
#                                             outside OneDrive
#   workflow not in the Actions tab        -> not at the repo root, not pushed, or
#                                             paths: does not match the changed files
#   job fails on GitHub, passes locally    -> missing install in the workflow, wrong
#                                             working-directory, or tests relying on
#                                             files you only have locally
#   Actions run is red from another file   -> other workflows also run; check only yours


# =============================================================================
# 8. FINAL CHECKLIST AND EXAM-DAY TIPS
# =============================================================================
#
#   [ ] python -m pytest --spec all green; collected count matches your tests
#   [ ] No describe_ typos, no missing imports
#   [ ] Unit tests: stubs, mocks, success AND failure, edge cases;
#       no doubles for plain state checks
#   [ ] System tests: fixtures set the state, tmp_path cleans up, no mocks,
#       a foreign-file test exists
#   [ ] Nothing left in the folder after the run (ls: no stray .log or .db)
#   [ ] Files are inside the `final` folder of your class repo
#   [ ] Workflow at the repo root, one job per runner, push trigger
#   [ ] Pushed, Actions green, test files visible on GitHub
#   [ ] Passed off with the instructor before leaving
#
# EXAM-DAY TIPS
#   - Start by reading the code, not writing tests. Fill in the section 2
#     questions first; they tell you which tests to write.
#   - Keep your old TestingSystems/test_mydb.py, the squirrel server fixture
#     and the practice-exam folder open as working examples.
#   - Grading is on quality, variety, coverage and intentional design: show
#     edge cases, and show that you control the environment.
#   - Rewrite the fixtures from memory at least once before the exam.