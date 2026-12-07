# Practice Exam 2

This is a second practice exam for the SE3150 final. It is built like the battery
practice exam, with the final's extra requirements added. Use only your own notes and
old assignments, and no AI. The solutions are in a separate zip, so don't open them
until you're done.

Run `use_raffle.py` and `use_wishlist.py` to see how the programs are used.

## Part 1 - Unit tests and test doubles (35%)

Create a unit test suite using Python, pytest, pytest-describe, pytest-spec, and
pytest-mock. The program under test is the Raffle class (raffle.py).

Write `test_raffle.py` to thoroughly verify the methods.
For `is_winner`, do not use test doubles, just write asserts.
For `play_many`, implement test doubles for `draw_ticket` and/or `is_winner` as you
deem appropriate. Use stubs to force the desired outcomes, and use mocks to verify the
implementation details (for example, that the methods were called correctly).
Do not patch the random module directly.

Be sure to verify both success and failure outcomes. Make sure you test edge cases.
All your tests must pass.

## Part 2 - System testing (35%)

Create a system test suite using Python, pytest, pytest-describe, and pytest-spec.
The application under test is WishList (wishlist.py), a pickle-backed list of gift ideas.

Write `test_wishlist.py`. Remember that system tests require you to control the
environment: set the system to the state you want before each test, and clean up after
yourself. Someone may try to break your environment.

## Part 3 - Continuous integration (20%)

Configure a continuous integration workflow that automates test runners for the two test
suites using GitHub Actions. Create a single workflow that includes one job for each of
the two test runners. Push it and check that both jobs are green on GitHub.

## Hints

- Read the code and understand it before writing any tests.
- `wishlist.pkl` is currently empty. Wise students copy it while it is empty so they can
  start with an empty database when they run their tests.
- Check that `collected N items` matches the number of tests you wrote.
