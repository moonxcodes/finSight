from app.snippets import make_snippet

CHUNK = ("Infosys annual report FY25, page 73\n" + "Strategy text. " * 30
         + "Revenues grew to ₹162,990 crore from ₹153,670 crore. " + "More text. " * 30)


def test_snippet_centres_on_figure_from_answer():
    snippet = make_snippet(CHUNK, "Revenue rose to ₹1,62,990 crore [S1].")
    assert "162,990" in snippet
    assert snippet.startswith("…")


def test_snippet_falls_back_to_start():
    snippet = make_snippet(CHUNK, "I couldn't find this in the reports.")
    assert snippet.startswith("Infosys annual report FY25")