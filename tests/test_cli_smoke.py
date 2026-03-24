from memory_cli.main import build_parser


def test_build_parser_accepts_init():
    parser = build_parser()
    args = parser.parse_args(["init"])
    assert args.command == "init"
