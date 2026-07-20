#!/usr/bin/env python3
import argparse
import base64
import os
import sys
import requests
from rhbz_tools.client import BugzillaClient


def main():
  parser = argparse.ArgumentParser(
      description=(
          "Fetch bug title, description, and attachments from Red Hat"
          " Bugzilla."
      )
  )
  parser.add_argument("bug_id", type=str, help="The Red Hat Bugzilla bug ID")
  parser.add_argument(
      "output_dir",
      type=str,
      help="Directory to save description and attachments",
  )

  args = parser.parse_args()
  bug_id = args.bug_id
  output_dir = args.output_dir

  if os.path.exists(output_dir) and os.listdir(output_dir):
    print(
        f"Error: Output directory '{output_dir}' exists and is not empty.",
        file=sys.stderr,
    )
    sys.exit(1)

  client = BugzillaClient()

  # 1. Fetch metadata and display summary confirmation.
  try:
    bug = client.get_bug(bug_id)
    if not bug:
      print(f"Error: Bug #{bug_id} not found.", file=sys.stderr)
      sys.exit(1)

    title = bug.get("summary", "No title found")
    print("=" * 60)
    print(f"BUG ID {bug_id}: {title}")
    print("=" * 60)
  except requests.RequestException as e:
    print(f"Error fetching bug metadata: {e}", file=sys.stderr)
    sys.exit(1)

  os.makedirs(output_dir, exist_ok=True)

  # 2. Fetch the description (Comment #0).
  try:
    comments = client.get_comments(bug_id)
    if comments:
      description = comments[0].get("text", "")
      desc_path = os.path.join(output_dir, "description.txt")
      with open(desc_path, "w", encoding="utf-8") as f:
        f.write(description)
      print(f"[+] Saved description -> {desc_path}")
    else:
      print("[-] No comments/description found.")
  except requests.RequestException as e:
    print(f"[-] Failed to fetch description: {e}", file=sys.stderr)

  # 3. Fetch and save attachments.
  try:
    attachments = client.get_attachments(bug_id)
    if not attachments:
      print("[-] No attachments found for this bug.")
    else:
      for att in attachments:
        file_name = att.get("file_name") or f"attachment_{att['id']}"
        raw_data = att.get("data")

        if not raw_data:
          print(f"[-] Skipping {file_name}: Empty data.")
          continue

        file_bytes = base64.b64decode(raw_data)
        file_path = os.path.join(output_dir, file_name)

        with open(file_path, "wb") as f:
          f.write(file_bytes)

        print(f"[+] Saved attachment  -> {file_path}")
  except requests.RequestException as e:
    print(f"[-] Failed to fetch attachments: {e}", file=sys.stderr)


if __name__ == "__main__":
  main()
