from textwrap import dedent, indent

from panprob.parsers.dsctex import parse
from panprob import ast, exceptions

from pytest import raises

# problems =============================================================================


def test_parses_empty_problem():
    tree = parse(r"\begin{prob}\end{prob}")

    assert tree == ast.Problem()


def test_parses_problem_with_text_inside():
    tree = parse(r"\begin{prob}hello world\end{prob}")

    expected = ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("hello world"),
                ]
            ),
        ]
    )

    assert tree == expected


def test_subproblems():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                This is the problem.

                \begin{subprobset}
                    \begin{subprob}
                        hello world
                    \end{subprob}

                    \begin{subprob}
                        goodbye world
                    \end{subprob}
                \end{subprobset}
            \end{prob}
            """
        )
    )

    expected = ast.Problem(
        children=[
            ast.Paragraph(children=[ast.Text("This is the problem.")]),
            ast.Subproblem(
                children=[
                    ast.Paragraph(
                        children=[
                            ast.Text("hello world"),
                        ]
                    ),
                ]
            ),
            ast.Subproblem(
                children=[
                    ast.Paragraph(
                        children=[
                            ast.Text("goodbye world"),
                        ]
                    ),
                ]
            ),
        ]
    )

    assert tree == expected


# text formatting ======================================================================


def test_parses_problem_with_bold_text():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                hello \textbf{world}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("hello "),
                    ast.Text("world", bold=True),
                ]
            ),
        ]
    )


def test_parses_problem_with_italic_text():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                hello \textit{world}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("hello "),
                    ast.Text("world", italic=True),
                ]
            )
        ]
    )


def test_parses_problem_with_emph():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                hello \emph{world}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("hello "),
                    ast.Text("world", italic=True),
                ]
            )
        ]
    )


def test_italic_text_keeps_inline_math():
    tree = parse(r"\begin{prob}\textit{and it stays above $c n^2$} forever\end{prob}")

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("and it stays above ", italic=True),
                    ast.InlineMath("c n^2"),
                    ast.Text(" forever"),
                ]
            )
        ]
    )


def test_bold_text_keeps_inline_code():
    tree = parse(
        r"\begin{prob}\textbf{No: \mintinline{python}{arr} may not be sorted}\end{prob}"
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("No: ", bold=True),
                    ast.InlineCode("python", "arr"),
                    ast.Text(" may not be sorted", bold=True),
                ]
            )
        ]
    )


def test_nested_styles_combine():
    tree = parse(r"\begin{prob}\textbf{a \emph{b} c}\end{prob}")

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("a ", bold=True),
                    ast.Text("b", bold=True, italic=True),
                    ast.Text(" c", bold=True),
                ]
            )
        ]
    )


def test_styled_text_gets_typography():
    tree = parse(r"\begin{prob}\emph{``in place''}\end{prob}")

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(children=[ast.Text("“in place”", italic=True)])
        ]
    )


def test_raises_if_styled_text_contains_a_block():
    with raises(exceptions.ParseError):
        parse(r"\begin{prob}\textbf{a $$x$$ b}\end{prob}")


# math =================================================================================


def test_parses_problem_with_inline_math():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                hello $f(x) \geq 42$
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("hello "),
                    ast.InlineMath(r"f(x) \geq 42"),
                ]
            ),
        ]
    )


def test_parses_problem_with_dollar_dollar_math():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                hello $$f(x) = 42$$
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("hello"),
                ]
            ),
            ast.DisplayMath("f(x) = 42"),
        ]
    )


def test_parses_problem_with_display_math():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                hello \[f(x) = 42\]
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("hello"),
                ]
            ),
            ast.DisplayMath("f(x) = 42"),
        ]
    )


def test_parses_problem_with_align():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \begin{align}
                    x &= 1 \\
                    y &= 2
                \end{align}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.AlignMath(
                "\n        x &= 1 \\\\\n        y &= 2\n    ",
                starred=False,
            ),
        ]
    )


def test_parses_problem_with_align_star():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \begin{align*}
                    x &= 1 \\
                    y &= 2
                \end{align*}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.AlignMath(
                "\n        x &= 1 \\\\\n        y &= 2\n    ",
                starred=True,
            ),
        ]
    )


# code =================================================================================


def test_parses_problem_with_minted_code_block():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \begin{minted}{python}
                def f(x):
                    return x + 1
                \end{minted}
            \end{prob}
            """
        )
    )

    code = dedent(
        r"""
            def f(x):
                return x + 1
            """
    )
    assert tree == ast.Problem(children=[ast.Code("python", code)])


def test_parses_problem_with_mintinline_code():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \mintinline{python}{def f(x): return x + 1}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.InlineCode("python", "def f(x): return x + 1"),
                ]
            ),
        ]
    )


def test_inputminted():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \inputminted{python}{code.py}
            \end{prob}
            """
        ),
    )

    assert tree == ast.Problem(
        children=[
            ast.CodeFile(
                "python",
                "code.py",
            )
        ]
    )


def test_input_minted_ignores_optional_arguments():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \inputminted[breaklines]{python}{code.py}
            \end{prob}
            """
        ),
    )

    assert tree == ast.Problem(
        children=[
            ast.CodeFile(
                "python",
                "code.py",
            )
        ]
    )


# response areas =======================================================================


def test_problem_with_multiple_choices():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \begin{choices}
                    \choice hello \textbf{world}
                    \choice goodbye world
                    \correctchoice goodbye world
                \end{choices}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.MultipleChoice(
                children=[
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("hello "),
                                    ast.Text("world", bold=True),
                                ]
                            ),
                        ]
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("goodbye world"),
                                ]
                            ),
                        ]
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("goodbye world"),
                                ]
                            ),
                        ],
                        correct=True,
                    ),
                ]
            )
        ]
    )


def test_problem_with_choices_spread_across_multiple_lines():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \begin{choices}
                    \choice {

                        hello \textbf{world}

                    }
                    \choice {

                        goodbye world

                    }
                    \correctchoice {

                        ok world

                    }
                \end{choices}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.MultipleChoice(
                children=[
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("hello "),
                                    ast.Text("world", bold=True),
                                ]
                            ),
                        ]
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("goodbye world"),
                                ]
                            ),
                        ]
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("ok world"),
                                ]
                            ),
                        ],
                        correct=True,
                    ),
                ]
            )
        ]
    )


def test_problem_with_choices_spread_across_multiple_lines_with_empty_choices():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \begin{choices}
                    \choice {

                    }
                    \choice {

                    }
                    \correctchoice {

                    }
                \end{choices}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.MultipleChoice(
                children=[
                    ast.Choice(children=[]),
                    ast.Choice(children=[]),
                    ast.Choice(
                        children=[],
                        correct=True,
                    ),
                ]
            )
        ]
    )


def test_problem_with_multiple_select():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \begin{choices}[rectangle]
                    \choice hello \textbf{world}
                    \choice goodbye world
                    \correctchoice goodbye world
                \end{choices}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.MultipleSelect(
                children=[
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("hello "),
                                    ast.Text("world", bold=True),
                                ]
                            ),
                        ]
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("goodbye world"),
                                ]
                            ),
                        ]
                    ),
                    ast.Choice(
                        children=[
                            ast.Paragraph(
                                children=[
                                    ast.Text("goodbye world"),
                                ]
                            ),
                        ],
                        correct=True,
                    ),
                ]
            )
        ]
    )


def test_problem_with_solution():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                hello world
                \begin{soln}
                    goodbye world
                \end{soln}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("hello world"),
                ]
            ),
            ast.Solution(
                children=[
                    ast.Paragraph(
                        children=[
                            ast.Text("goodbye world"),
                        ]
                    ),
                ]
            ),
        ]
    )


def test_problem_with_Tf():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                hello world
                \Tf{}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("hello world"),
                ]
            ),
            ast.TrueFalse(solution=True),
        ]
    )


def test_problem_with_tF():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                hello world
                \tF{}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("hello world"),
                ]
            ),
            ast.TrueFalse(solution=False),
        ]
    )


def test_inline_response_box():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                The answer is: \inlineresponsebox[1in]{some math: $f(x) \geq 42$}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("The answer is: "),
                    ast.InlineResponseBox(
                        children=[
                            ast.Text("some math: "),
                            ast.InlineMath(r"f(x) \geq 42"),
                        ]
                    ),
                ]
            ),
        ]
    )


def test_inline_responsebox_on_own_line_creates_a_new_paragraph():
    latex = dedent(
        r"""
        \begin{prob}

            And this is an inline response box:

            \inlineresponsebox{yes}

        \end{prob}
        """
    )

    tree = parse(latex)

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("And this is an inline response box:"),
                ]
            ),
            ast.Paragraph(
                children=[
                    ast.InlineResponseBox(
                        children=[
                            ast.Text("yes"),
                        ]
                    )
                ]
            ),
        ]
    )


# media ================================================================================


def test_includegraphics():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \includegraphics{image.png}
            \end{prob}
            """
        ),
    )

    assert tree == ast.Problem(
        children=[
            ast.ImageFile(
                relative_path="image.png",
            )
        ]
    )


def test_include_graphics_ignores_optional_argument():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \includegraphics[width=1in]{image.png}
            \end{prob}
            """
        ),
    )

    assert tree == ast.Problem(
        children=[
            ast.ImageFile(
                relative_path="image.png",
            )
        ]
    )


# whitespace ===========================================================================

# TexSoup's .contents omits whitespace-only strings, so these spaces and paragraph
# breaks used to be lost.


def test_keeps_space_after_inline_math():
    tree = parse(r"\begin{prob}is $c, d$ (4 edges)\end{prob}")

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("is "),
                    ast.InlineMath("c, d"),
                    ast.Text(" (4 edges)"),
                ]
            )
        ]
    )


def test_keeps_space_after_command():
    tree = parse(r"\begin{prob}\emph{exactly} $V-1$ times\end{prob}")

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("exactly", italic=True),
                    ast.Text(" "),
                    ast.InlineMath("V-1"),
                    ast.Text(" times"),
                ]
            )
        ]
    )


def test_keeps_space_between_inline_math_and_inline_code():
    tree = parse(r"\begin{prob}$x$ \mintinline{python}{y} $z$\end{prob}")

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.InlineMath("x"),
                    ast.Text(" "),
                    ast.InlineCode("python", "y"),
                    ast.Text(" "),
                    ast.InlineMath("z"),
                ]
            )
        ]
    )


def test_keeps_space_inside_command_argument():
    tree = parse(r"\begin{prob}\inlineresponsebox{$x$ $y$}\end{prob}")

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.InlineResponseBox(
                        children=[ast.InlineMath("x"), ast.Text(" "), ast.InlineMath("y")]
                    )
                ]
            )
        ]
    )


def test_paragraph_break_after_inline_math():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                The answer is $\Theta(1)$

                Let $n$ be the length.
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[ast.Text("The answer is "), ast.InlineMath(r"\Theta(1)")]
            ),
            ast.Paragraph(
                children=[
                    ast.Text("Let "),
                    ast.InlineMath("n"),
                    ast.Text(" be the length."),
                ]
            ),
        ]
    )


def test_paragraph_break_on_a_line_of_spaces():
    tree = parse("\\begin{prob}\n    one\n    \n    two\n\\end{prob}")

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(children=[ast.Text("one")]),
            ast.Paragraph(children=[ast.Text("two")]),
        ]
    )


def test_whitespace_between_blocks_makes_no_paragraphs():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                $$x$$

                \begin{choices}
                    \choice one

                    \correctchoice{two}

                \end{choices}

                \begin{soln}
                    Because.
                \end{soln}

            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.DisplayMath("x"),
            ast.MultipleChoice(
                children=[
                    ast.Choice(children=[ast.Paragraph(children=[ast.Text("one")])]),
                    ast.Choice(
                        correct=True,
                        children=[ast.Paragraph(children=[ast.Text("two")])],
                    ),
                ]
            ),
            ast.Solution(children=[ast.Paragraph(children=[ast.Text("Because.")])]),
        ]
    )


def test_minted_keeps_blank_lines_after_brackets_and_braces():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \begin{minted}{python}
                x = arr[0]

                y = {1: 2}

                z = f(x)
                \end{minted}
            \end{prob}
            """
        )
    )

    code = "\nx = arr[0]\n\ny = {1: 2}\n\nz = f(x)\n"
    assert tree == ast.Problem(children=[ast.Code("python", code)])


def test_environment_arguments_separated_by_whitespace():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                \begin{choices}[rectangle]
                    \choice one
                \end{choices}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.MultipleSelect(
                children=[
                    ast.Choice(children=[ast.Paragraph(children=[ast.Text("one")])])
                ]
            )
        ]
    )


# typography ===========================================================================


def test_converts_tex_quotes_and_dashes_in_text():
    tree = parse(r"\begin{prob}a ``2-chain'' graph -- pages 1--2 --- done\end{prob}")

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[ast.Text("a “2-chain” graph – pages 1–2 — done")]
            )
        ]
    )


def test_converts_quotes_around_commands_and_math():
    tree = parse(r"\begin{prob}``$x$'' and $a$--$b$\end{prob}")

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("“"),
                    ast.InlineMath("x"),
                    ast.Text("” and "),
                    ast.InlineMath("a"),
                    ast.Text("–"),
                    ast.InlineMath("b"),
                ]
            )
        ]
    )


def test_does_not_convert_typography_in_math_or_code():
    tree = parse(
        dedent(
            r"""
            \begin{prob}
                $x'' -- y$ \mintinline{python}{x -- y}

                $$f'' --- g$$

                \begin{minted}{python}
                x = "``" # <-- here
                \end{minted}
            \end{prob}
            """
        )
    )

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.InlineMath("x'' -- y"),
                    ast.Text(" "),
                    ast.InlineCode("python", "x -- y"),
                ]
            ),
            ast.DisplayMath("f'' --- g"),
            ast.Code("python", '\nx = "``" # <-- here\n'),
        ]
    )


def test_leaves_single_quotes_and_hyphens_alone():
    tree = parse(r"\begin{prob}it's a well-known `fact'\end{prob}")

    assert tree == ast.Problem(
        children=[ast.Paragraph(children=[ast.Text("it's a well-known `fact'")])]
    )


# custom converters ====================================================================


def test_overriding_existing_converter():
    latex = r"""
    \begin{prob}
        \textbf{Testing}
    \end{prob}
    """

    def convert_textbf(node, children):
        return ast.Paragraph(children=[ast.Text("IT WORKED", italic=True)])

    tree = parse(latex, command_converters={"textbf": convert_textbf})

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.Text("IT WORKED", italic=True),
                ]
            ),
        ]
    )


def test_extending_with_new_converter():
    latex = r"""
    \begin{prob}
        \python{this}
    \end{prob}
    """

    def convert_python(command, children):
        return ast.Paragraph(
            children=[ast.InlineCode("python", command.args[0].raw_contents)]
        )

    tree = parse(latex, command_converters={"python": convert_python})

    assert tree == ast.Problem(
        children=[
            ast.Paragraph(
                children=[
                    ast.InlineCode("python", "this"),
                ]
            ),
        ]
    )


# error handling =======================================================================


def test_raises_when_latex_is_malformed():
    latex = r"""
    \begin{prob}
        \textbf{Testing
    \end{prob}
    """

    with raises(exceptions.ParseError):
        parse(latex)


def test_raises_when_an_unknown_command_is_used():
    latex = r"""
    \begin{prob}
        \unknown{this}
    \end{prob}
    """

    with raises(exceptions.ParseError):
        parse(latex)


def test_raises_when_an_unknown_environment_is_used():
    latex = r"""
    \begin{prob}
        \begin{unknown}
            this
        \end{unknown}
    \end{prob}
    """

    with raises(exceptions.ParseError):
        parse(latex)


def test_raises_when_input_has_more_than_one_problem():
    latex = r"""
    \begin{prob}
        this
    \end{prob}

    \begin{soln}
        that
    \end{soln}
    """

    with raises(exceptions.ParseError):
        parse(latex)


def test_raises_when_the_problem_is_in_an_enviroment_that_isnt_a_problem():
    latex = r"""
    \begin{soln}
        testing
    \end{soln}
    """

    with raises(exceptions.ParseError):
        parse(latex)


def test_raises_if_inline_responsebox_doesnt_contain_single_paragraph():
    latex = r"""
    \begin{prob}
        \inlineresponsebox{
                this is the first paragraph

                and this is the second
        }
    \end{prob}
    """

    with raises(exceptions.ParseError):
        parse(latex)


def test_raises_when_input_is_blank():
    with raises(exceptions.ParseError):
        parse(
            dedent(
                """


                """
            )
        )
