import requests

DEFAULT_BUGZILLA_URL = "https://bugzilla.redhat.com"


class BugzillaClient:
  """Client wrapper for interacting with the Red Hat Bugzilla REST API."""

  def __init__(self, base_url=DEFAULT_BUGZILLA_URL, api_key=None):
    self.base_url = base_url.rstrip("/")
    self.headers = {"Accept": "application/json"}
    if api_key:
      self.headers["X-BUGZILLA-API-KEY"] = api_key

  def get_bug(self, bug_id):
    """Fetch metadata for a single bug by ID."""
    url = f"{self.base_url}/rest/bug/{bug_id}"
    res = requests.get(url, headers=self.headers)
    res.raise_for_status()
    bugs = res.json().get("bugs", [])
    return bugs[0] if bugs else None

  def search_bugs(
      self, product, component, status="__open__", limit=None, fields=None
  ):
    """Search for bugs matching specified product, component, and status."""
    url = f"{self.base_url}/rest/bug"
    params = {
        "product": product,
        "component": component,
        "bug_status": status,
    }

    if fields:
      params["include_fields"] = (
          ",".join(fields) if isinstance(fields, list) else fields
      )

    res = requests.get(url, params=params, headers=self.headers)
    res.raise_for_status()
    bugs = res.json().get("bugs", [])

    if limit and limit > 0:
      bugs = bugs[:limit]

    return bugs

  def get_comments(self, bug_id):
    """Fetch all comments for a specific bug ID."""
    url = f"{self.base_url}/rest/bug/{bug_id}/comment"
    res = requests.get(url, headers=self.headers)
    res.raise_for_status()
    return (
        res.json().get("bugs", {}).get(str(bug_id), {}).get("comments", [])
    )

  def get_attachments(self, bug_id, fields=None):
    """Fetch attachments metadata or payload data for a bug ID."""
    url = f"{self.base_url}/rest/bug/{bug_id}/attachment"
    params = {}

    if fields:
      params["include_fields"] = (
          ",".join(fields) if isinstance(fields, list) else fields
      )

    res = requests.get(url, params=params, headers=self.headers)
    res.raise_for_status()
    return res.json().get("bugs", {}).get(str(bug_id), [])
