"""Ask the course finder from the terminal.

    python -m finder.cli "How much is data science in Penang?"
"""
from __future__ import annotations

import argparse
import textwrap

from dotenv import load_dotenv

from .answerer import CourseFinder


def format_answer(answer) -> str:
    lines = [f"Q: {answer.question}", f"Mode: {answer.mode}", "", answer.answer, ""]
    if answer.sources:
        lines.append("Sources:")
        for s in answer.sources:
            lines.append(f"  [{s.number}] {s.label}  (score {s.score:.2f})")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Ask questions about university programmes.")
    parser.add_argument("question", nargs="+")
    parser.add_argument("-k", type=int, default=4, help="number of sources to retrieve")
    parser.add_argument("--demo", action="store_true", help="force demo mode (no API calls)")
    args = parser.parse_args(argv)

    finder = CourseFinder(api_key="" if args.demo else None)
    answer = finder.ask(" ".join(args.question), k=args.k)
    for line in format_answer(answer).splitlines():
        print(textwrap.fill(line, 88, subsequent_indent="  ") if line else "")


if __name__ == "__main__":
    main()
