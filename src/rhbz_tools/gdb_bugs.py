#!/usr/bin/env python3
import argparse
import sys
import requests
from rhbz_tools.client import BugzillaClient


def main():
  parser = argparse.ArgumentParser(
      description="List open Fedora gdb bugs from Red Hat Bugzilla."
  )
  parser.add_argument(
      "-l",
      "--limit",
      type=int,
      default=None,
      help="Limit the maximum number of bugs to display",
  )
  parser.add_argument(
      "-c",
      "--count",
      action="store_true",
      help="Print only the count of matching bugs",
  )
  parser.add_argument(
      "-w",
      "--wide",
      action="store_true",
      help="Do not trim summary line length",
  )
  args = parser.parse_args()

  if not args.count:
    print("Fetching open bugs for Fedora / gdb...")

  client = BugzillaClient()
  fields = [
      "id",
      "summary",
      "status",
      "severity",
      "priority",
      "assigned_to",
      "creation_time",
  ]

  try:
    bugs = client.search_bugs(
        product="Fedora", component="gdb", limit=args.limit, fields=fields
    )
  except requests.RequestException as e:
    print(f"Error querying Bugzilla API: {e}", file=sys.stderr)
    sys.exit(1)

  if args.count:
    print(len(bugs))
    return

  if not bugs:
    print("No open bugs found for Fedora component 'gdb'.")
    return

  print(f"\nFound {len(bugs)} open bug(s):\n")

  header = f"{'BUG ID':<10} | {'STATUS':<12} | {'SEVERITY':<12} | {'SUMMARY'}"
  print(header)
  print("-" * 82)

  for bug in bugs:
    bug_id = str(bug.get("id", ""))
    status = bug.get("status", "")
    severity = bug.get("severity", "unspecified")
    summary = bug.get("summary", "")

    if not args.wide and len(summary) > 60:
      summary = summary[:57] + "..."

    print(f"{bug_id:<10} | {status:<12} | {severity:<12} | {summary}")


if __name__ == "__main__":
  main()
