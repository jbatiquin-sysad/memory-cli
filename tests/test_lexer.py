from memory_cli.parser.lexer import lex_lines


def test_lex_lines_splits_input():
    assert lex_lines("a\nb") == ["a", "b"]
