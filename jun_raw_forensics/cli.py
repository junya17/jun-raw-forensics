import argparse
import json
import sys

from pathlib import Path

from engine.analyzer import (
    analyze_raw,
    ENGINE_VERSION
)


EXIT_CODES = {
    "PASS": 0,
    "ERROR": 1,
    "PARTIAL": 3,
    "INTEGRITY_ERROR": 4
}


def build_parser():

    parser = argparse.ArgumentParser(
        prog="rawforensics",
        description="RAW Image Forensic Analysis Tool"
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {ENGINE_VERSION}"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    analyze = commands.add_parser(
        "analyze",
        help="Perform full RAW forensic analysis"
    )

    analyze.add_argument(
        "file",
        type=Path,
        help="Input RAW image"
    )

    analyze.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output JSON report"
    )

    analyze.add_argument(
        "--json",
        action="store_true",
        help="Print JSON to stdout"
    )

    return parser


def print_summary(report):

    print(
        f"RAW FORENSICS ENGINE "
        f"v{ENGINE_VERSION}"
    )

    print("-" * 40)

    print(
        f"Source: "
        f"{report['source']['filename']}"
    )

    print("-" * 40)

    for name, result in report["analyses"].items():

        status = result["status"]

        elapsed = result[
            "processing_time_seconds"
        ]

        print(
            f"{name.capitalize():16}"
            f"[{status}] "
            f"{elapsed:.3f}s"
        )

    print("-" * 40)

    integrity = report["integrity"]

    summary = report["summary"]

    print(
        "Source unchanged: "
        f"{integrity['source_unchanged']}"
    )

    print(
        "Authenticity: "
        f"{summary['authenticity_verdict']}"
    )

    print(
        f"Status: {summary['status']}"
    )

    print(
        "Processing time: "
        f"{summary['total_processing_time_seconds']:.3f}s"
    )


def run_analysis(args):

    source = args.file.expanduser().resolve()

    output = None

    if args.output is not None:

        output = args.output.expanduser().resolve()

        if source == output:

            raise ValueError(
                "Output must not overwrite input"
            )

        if output.exists():

            raise FileExistsError(
                "Output file already exists"
            )

    report = analyze_raw(source)

    serialized = json.dumps(
        report,
        indent=2,
        allow_nan=False
    )

    if output is not None:

        with output.open(
            "x",
            encoding="utf-8"
        ) as file:

            file.write(serialized + "\n")

    if args.json:

        print(serialized)

    else:

        print_summary(report)

    if output is not None:

        print(
            f"Report saved: {output}",
            file=sys.stderr
        )

    return EXIT_CODES.get(
        report["summary"]["status"],
        1
    )


def main(argv=None):

    parser = build_parser()

    args = parser.parse_args(argv)

    try:

        if args.command == "analyze":

            return run_analysis(args)

    except KeyboardInterrupt:

        print(
            "Analysis interrupted",
            file=sys.stderr
        )

        return 130

    except Exception as exc:

        print(
            f"ERROR: {type(exc).__name__}: {exc}",
            file=sys.stderr
        )

        return 1

    return 1
