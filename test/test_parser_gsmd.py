from textwrap import dedent, indent

from panprob.parsers.gsmd import parse
from panprob import ast, exceptions

from pytest import raises


def test_empty_problem():
    md = dedent(
        """



        """
    )

    expected = ast.Problem(children=[])

    assert parse(md) == expected


def test_simple_problem():
    md = dedent(
        """
        This is the problem.
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(children=[ast.Text("This is the problem.")]),
        ]
    )

    assert parse(md) == expected


def test_bold_text():
    md = dedent(
        """
        This is the **problem here**.
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("This is the "),
                    ast.Text("problem here", bold=True),
                    ast.Text("."),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_italic_text():
    md = dedent(
        """
        This is the *problem here*.
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("This is the "),
                    ast.Text("problem here", italic=True),
                    ast.Text("."),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_inline_code():
    md = dedent(
        """
        This is the `code`.
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("This is the "),
                    ast.InlineCode("text", "code"),
                    ast.Text("."),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_fenced_code_block():
    md = dedent(
        """
        This is the code:

        ```lua
        local x = 42
        ```
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("This is the code:"),
                ]
            ),
            ast.Code("lua", "local x = 42\n"),
        ]
    )

    assert parse(md) == expected


def test_image():
    md = dedent(
        """
        ![alt text](images/foo.png)
        """
    )

    expected = ast.Problem(
        children=[
            ast.ImageFile("images/foo.png"),
        ]
    )

    assert parse(md) == expected


def test_inline_math():
    md = dedent(
        """
        This is math: $$x^2$$.
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("This is math: "),
                    ast.InlineMath("x^2"),
                    ast.Text("."),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_inline_math_with_multiple_pieces_of_math_on_same_line():
    md = dedent(
        """
        This is math: $$x^2$$ and $$y^2$$.
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("This is math: "),
                    ast.InlineMath("x^2"),
                    ast.Text(" and "),
                    ast.InlineMath("y^2"),
                    ast.Text("."),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_inline_math_containing_a_literal():
    md = dedent(
        r"""
        This is math: $$\{a, b, c\}$$.
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("This is math: "),
                    ast.InlineMath(r"\{a, b, c\}"),
                    ast.Text("."),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_solution():
    md = dedent(
        """
        This is a solution:

        [[Testing this]]
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("This is a solution:"),
                ]
            ),
            ast.Solution(
                children=[
                    ast.Paragraph(
                        children=[
                            ast.Text("Testing this"),
                        ]
                    )
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_solution_contents_are_parsed():
    md = dedent(
        """
        This is a solution:

        [[Testing $$x = 42$$]]
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("This is a solution:"),
                ]
            ),
            ast.Solution(
                children=[
                    ast.Paragraph(
                        children=[
                            ast.Text("Testing "),
                            ast.InlineMath("x = 42"),
                        ]
                    )
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_solution_on_consecutive_lines_is_one_solution_with_paragraphs():
    md = dedent(
        """
        [[$$x = 42$$.]]
        [[Because it is the answer.]]
        """
    )

    expected = ast.Problem(
        children=[
            ast.Solution(
                children=[
                    ast.Paragraph(children=[ast.InlineMath("x = 42"), ast.Text(".")]),
                    ast.Paragraph(children=[ast.Text("Because it is the answer.")]),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_empty_solution_lines_between_paragraphs_are_ignored():
    md = dedent(
        """
        [[First.]]
        [[]]
        [[Second.]]
        """
    )

    expected = ast.Problem(
        children=[
            ast.Solution(
                children=[
                    ast.Paragraph(children=[ast.Text("First.")]),
                    ast.Paragraph(children=[ast.Text("Second.")]),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_solutions_separated_by_a_blank_line_are_separate():
    md = dedent(
        """
        [[First.]]

        [[Second.]]
        """
    )

    expected = ast.Problem(
        children=[
            ast.Solution(children=[ast.Paragraph(children=[ast.Text("First.")])]),
            ast.Solution(children=[ast.Paragraph(children=[ast.Text("Second.")])]),
        ]
    )

    assert parse(md) == expected


def test_multiple_choices():
    md = dedent(
        """
        ( ) foo
        (x) bar
        ( ) baz
        """
    )

    expected = ast.Problem(
        children=[
            ast.MultipleChoice(
                children=[
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("foo"),
                                ]
                            )
                        ]
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("bar"),
                                ]
                            )
                        ],
                        correct=True,
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("baz"),
                                ]
                            )
                        ]
                    ),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_multiple_choices_without_choice_content():
    md = dedent(
        """
        ( ) foo
        (x)
        ( ) baz
        """
    )

    expected = ast.Problem(
        children=[
            ast.MultipleChoice(
                children=[
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("foo"),
                                ]
                            )
                        ]
                    ),
                    ast.Choice(
                        children=[],
                        correct=True,
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("baz"),
                                ]
                            )
                        ]
                    ),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_multiple_choices_parses_recursively():
    md = dedent(
        """
        ( ) foo $$x = 42$$
        (x) bar
        ( ) baz
        """
    )

    expected = ast.Problem(
        children=[
            ast.MultipleChoice(
                children=[
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("foo "),
                                    ast.InlineMath("x = 42"),
                                ]
                            )
                        ]
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("bar"),
                                ]
                            )
                        ],
                        correct=True,
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("baz"),
                                ]
                            )
                        ]
                    ),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_multiple_select():
    md = dedent(
        """
        [ ] foo
        [x] bar
        [ ] baz
        """
    )

    expected = ast.Problem(
        children=[
            ast.MultipleSelect(
                children=[
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("foo"),
                                ]
                            )
                        ]
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("bar"),
                                ]
                            )
                        ],
                        correct=True,
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("baz"),
                                ]
                            )
                        ]
                    ),
                ]
            ),
        ]
    )

    assert parse(md) == expected


def test_inline_response_box():
    md = dedent(
        """
        [____]($$f(x) = 42$$)
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.InlineResponseBox(
                        children=[
                            ast.InlineMath("f(x) = 42"),
                        ]
                    ),
                ]
            )
        ]
    )

    assert parse(md) == expected


# error handling =======================================================================


def test_inline_response_box_without_answer_raises():
    md = dedent(
        """
        [____]()
        """
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.InlineResponseBox(children=[]),
                ]
            )
        ]
    )

    with raises(exceptions.ParseError):
        parse(md)


def test_inline_image_raises_error():
    """We don't support inline images in PanProb."""
    md = dedent(
        """
        This is an inline image: ![alt text](images/foo.png)
        """
    )

    with raises(exceptions.ParseError):
        parse(md)


# line breaks ==========================================================================


def test_soft_line_break_becomes_a_space():
    md = dedent(
        """
        Consider the tree.
        Define $$x$$ to be
        **its height**.
        """
    )

    assert parse(md) == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("Consider the tree."),
                    ast.Text(" "),
                    ast.Text("Define "),
                    ast.InlineMath("x"),
                    ast.Text(" to be"),
                    ast.Text(" "),
                    ast.Text("its height", bold=True),
                    ast.Text("."),
                ]
            )
        ]
    )


def test_hard_line_break_becomes_a_space():
    md = "one  \ntwo\\\nthree\n"

    assert parse(md) == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("one"),
                    ast.Text(" "),
                    ast.Text("two"),
                    ast.Text(" "),
                    ast.Text("three"),
                ]
            )
        ]
    )
