#!/usr/bin/env python3
import argparse
import sys
import requests
from rhbz_tools.client import BugzillaClient


def is_noise_comment(text):
  stripped = text.strip()
  if not stripped:
    return True

  lines = [line.strip() for line in stripped.splitlines() if line.strip()]
  if len(lines) == 2 and lines[0].startswith("Created attachment ") and lines[1].startswith("File: "):
    return True

  return False


def main():
  parser = argparse.ArgumentParser(
      description=(
          "View metadata, comments, and attachment summary for a Red Hat"
          " Bugzilla bug."
      )
  )
  parser.add_argument("bug_id", type=str, help="The Red Hat Bugzilla bug ID")
  parser.add_argument(
      "-a",
      "--all-comments",
      action="store_true",
      help="Show all comments including automated system noise",
  )
  args = parser.parse_args()

  bug_id = args.bug_id
  client = BugzillaClient()

  # 1. Fetch metadata.
  try:
    bug = client.get_bug(bug_id)
    if not bug:
      print(f"Error: Bug #{bug_id} not found.", file=sys.stderr)
      sys.exit(1)
  except requests.RequestException as e:
    print(f"Error fetching bug metadata: {e}", file=sys.stderr)
    sys.exit(1)

  summary = bug.get("summary", "N/A")
  status = bug.get("status", "N/A")
  severity = bug.get("severity", "N/A")
  priority = bug.get("priority", "N/A")
  assignee = bug.get("assigned_to", "N/A")
  creator = bug.get("creator", "N/A")
  created = bug.get("creation_time", "N/A")

  # Construct the web URL using client base_url.
  bug_url = f"{client.base_url}/show_bug.cgi?id={bug_id}"

  print("=" * 80)
  print(f"BUG #{bug_id}: {summary}")
  print("=" * 80)
  print(f"Url:        {bug_url}")
  print(f"Status:     {status:<15} | Severity: {severity:<15}")
  print(f"Priority:   {priority:<15} | Assignee: {assignee}")
  print(f"Creator:    {creator:<15} | Created:  {created}")
  print("-" * 80)

  # 2. Fetch attachments (lightweight metadata query).
  try:
    att_fields = ["id", "file_name", "summary", "size", "creator"]
    attachments = client.get_attachments(bug_id, fields=att_fields)

    print("ATTACHMENTS:")
    if not attachments:
      print("  (None)")
    else:
      for att in attachments:
        att_id = att.get("id")
        file_name = att.get("file_name", "unnamed")
        att_summary = att.get("summary", "")
        size = att.get("size", 0)

        size_str = f"{size / 1024:.1f} KB" if size >= 1024 else f"{size} B"
        desc_str = f" - {att_summary}" if att_summary else ""
        print(f"  [{att_id}] {file_name} ({size_str}){desc_str}")
  except requests.RequestException as e:
    print(f"  [-] Failed to fetch attachments: {e}", file=sys.stderr)

  print("-" * 80)

  # 3. Fetch comments.
  try:
    comments = client.get_comments(bug_id)

    print("COMMENTS:")
    if not comments:
      print("  (No comments found)")
    else:
      filtered_count = 0
      for idx, c in enumerate(comments):
        text = c.get("text", "")
        author = c.get("author", "unknown")
        time = c.get("time", "")

        if not args.all_comments and is_noise_comment(text):
          filtered_count += 1
          continue

        comment_num = c.get("count", idx)
        print(f"\n--- Comment #{comment_num} | {author} | {time} ---")
        print(text)

      if filtered_count > 0:
        print(
            f"\n[Note: Filtered out {filtered_count} automated attachment"
            " comment(s). Pass -a or --all-comments to show all.]"
        )
  except requests.RequestException as e:
    print(f"[-] Failed to fetch comments: {e}", file=sys.stderr)


if __name__ == "__main__":
  main()
