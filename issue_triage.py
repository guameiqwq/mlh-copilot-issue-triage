#!/usr/bin/env python3
"""Print a shortlist of issues labeled good first issue or help wanted."""

import argparse
import json
import sys


SHORTLIST_LABELS = {"good first issue", "help wanted"}


def positive_integer(value):
    """Parse a positive integer for --limit."""
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be a positive integer")
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def load_issues(path):
    try:
        with open(path, "r", encoding="utf-8") as input_file:
            data = json.load(input_file)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"malformed JSON at line {error.lineno}, column {error.colno}"
        ) from None
    except (OSError, UnicodeError) as error:
        raise ValueError(f"cannot read input: {error}") from None

    if not isinstance(data, list):
        raise ValueError("input must be a JSON array")

    for index, issue in enumerate(data, start=1):
        if not isinstance(issue, dict):
            raise ValueError(f"issue {index} must be an object")

        number = issue.get("number")
        if isinstance(number, bool) or not isinstance(number, int):
            raise ValueError(f"issue {index}: number must be an integer")

        if not isinstance(issue.get("title"), str):
            raise ValueError(f"issue {index}: title must be text")

        labels = issue.get("labels")
        if not isinstance(labels, list) or not all(
            isinstance(label, str) for label in labels
        ):
            raise ValueError(f"issue {index}: labels must be an array of text")

    return data


def main():
    parser = argparse.ArgumentParser(
        description="Shortlist issues labeled good first issue or help wanted."
    )
    parser.add_argument("input", help="path to a JSON file containing an issue array")
    parser.add_argument(
        "--label",
        help="include only issues that also have this label (case-insensitive)",
    )
    parser.add_argument(
        "--limit",
        type=positive_integer,
        help="maximum number of issues to print (must be positive)",
    )
    args = parser.parse_args()

    try:
        issues = load_issues(args.input)
    except ValueError as error:
        print(f"issue_triage.py: {error}", file=sys.stderr)
        return 2

    requested_label = args.label.casefold() if args.label is not None else None
    shortlist = []

    for issue in issues:
        normalized_labels = {label.casefold() for label in issue["labels"]}
        matching_shortlist_labels = normalized_labels & SHORTLIST_LABELS
        if not matching_shortlist_labels:
            continue
        if requested_label is not None and requested_label not in normalized_labels:
            continue

        priority = 0 if "good first issue" in matching_shortlist_labels else 1
        shortlist.append((priority, issue["number"], issue))

    shortlist.sort(key=lambda item: (item[0], item[1]))
    if args.limit is not None:
        shortlist = shortlist[: args.limit]

    if not shortlist:
        print("No matching issues found.")
        return 0

    print("Issue shortlist:")
    for _, _, issue in shortlist:
        labels = ", ".join(issue["labels"])
        print(f'#{issue["number"]} — {issue["title"]} (labels: {labels})')

    return 0


if __name__ == "__main__":
    sys.exit(main())