Welcome to the Final Exam for SE3150

When reading over the capabilities of the ChristmasList class, you will 
undoubtably notice that there is a function that prints out the christmas list.

Yes, I want you to test that function as well. I realize that we haven't talked about
testing text-based printouts, so here is a quick note about it.

pytest includes a built-in fixture called capsys which, when requested in your tests
contains the things that would have been printed to the console during your test. This can help 
you test things that get printed with python print statements. 

To use capsys, include it as an argument for your test, and then call readouterr() to
copy the captured txt into an object. Like so:

def test_output(capsys):

    # do some stuff here to setup the test

    #call the function that prints stuff
    cl.print_list()

    #captured will now be a string that contains whatever was printed.
    captured = capsys.readouterr()
    assert captured == "[x] bb gun\n"


