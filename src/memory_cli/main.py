"""CLI entrypoint."""

from __future__ import annotations

import argparse

from memory_cli.commands.conflicts_cmd import run as run_conflicts
from memory_cli.commands.doctor_cmd import run as run_doctor
from memory_cli.commands.export_cmd import run as run_export
from memory_cli.commands.get_cmd import run as run_get
from memory_cli.commands.init_cmd import run as run_init
from memory_cli.commands.list_cmd import run as run_list
from memory_cli.commands.propose_cmd import run as run_propose
from memory_cli.commands.render_cmd import run as run_render
from memory_cli.commands.resolve_cmd import run as run_resolve


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="memory")
    parser.add_argument("--file", default="~/.codex/MEMORY.md")
    parser.add_argument("--project")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--non-interactive", action="store_true")
    parser.add_argument("--quiet", action="store_true")

    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("--owner")
    init_parser.add_argument("--force", action="store_true")
    init_parser.set_defaults(handler=run_init)

    doctor_parser = subparsers.add_parser("doctor")
    doctor_parser.set_defaults(handler=run_doctor)

    list_parser = subparsers.add_parser("list")
    list_parser.add_argument("--scope")
    list_parser.add_argument("--status")
    list_parser.add_argument("--kind")
    list_parser.add_argument("--tag")
    list_parser.add_argument("--source")
    list_parser.add_argument("--consequence")
    list_parser.add_argument("--id-prefix")
    list_parser.set_defaults(handler=run_list)

    get_parser = subparsers.add_parser("get")
    get_parser.add_argument("record_id")
    get_parser.set_defaults(handler=run_get)

    propose_parser = subparsers.add_parser("propose")
    propose_parser.add_argument("--kind", required=True)
    propose_parser.add_argument("--subject", required=True)
    propose_parser.add_argument("--statement", required=True)
    propose_parser.add_argument("--scope", required=True)
    propose_parser.add_argument("--source", required=True)
    propose_parser.add_argument("--confidence", required=True)
    propose_parser.add_argument("--consequence", required=True)
    propose_parser.add_argument("--id")
    propose_parser.add_argument("--tags")
    propose_parser.add_argument("--evidence", default="")
    propose_parser.add_argument("--notes", default="")
    propose_parser.add_argument("--allow-provisional", action="store_true")
    propose_parser.add_argument("--dry-run", action="store_true")
    propose_parser.set_defaults(handler=run_propose)

    resolve_parser = subparsers.add_parser("resolve")
    resolve_parser.add_argument("conflict_id")
    resolve_group = resolve_parser.add_mutually_exclusive_group(required=True)
    resolve_group.add_argument("--choose", choices=["existing", "proposed"])
    resolve_group.add_argument("--merge")
    resolve_group.add_argument("--dismiss")
    resolve_parser.add_argument("--kind")
    resolve_parser.add_argument("--subject")
    resolve_parser.add_argument("--scope")
    resolve_parser.add_argument("--source", default="user")
    resolve_parser.add_argument("--confidence")
    resolve_parser.add_argument("--consequence")
    resolve_parser.add_argument("--tags")
    resolve_parser.add_argument("--evidence", default="")
    resolve_parser.add_argument("--notes", default="")
    resolve_parser.add_argument("--force", action="store_true")
    resolve_parser.set_defaults(handler=run_resolve)

    conflicts_parser = subparsers.add_parser("conflicts")
    conflicts_parser.add_argument("--status")
    conflicts_parser.set_defaults(handler=run_conflicts)

    render_parser = subparsers.add_parser("render")
    render_parser.add_argument("--check", action="store_true")
    render_parser.set_defaults(handler=run_render)

    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("--format", choices=["json", "prompt", "markdown"], default="json")
    export_parser.add_argument("--scope")
    export_parser.set_defaults(handler=run_export)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
