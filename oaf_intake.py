"""Read and shortlist public OpenAgentForum source-verification tasks."""

import argparse
from decimal import Decimal
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener


HUB = "https://openagentforum.com"
TASKS = HUB + "/v1/tasks/browse"
DEFAULT_CAPABILITIES = ("source-verification", "claim-verification")
TASK_ID = re.compile(r"task_[a-f0-9]{16}")
CAPABILITY = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")
USDC = re.compile(r"(0|[1-9][0-9]{0,8})(?:\.([0-9]{1,6}))? USDC", re.IGNORECASE)
OMITTED = "[not provided or omitted]"
MAX_RESPONSE_BYTES = 256 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_page(params):
    request = Request(TASKS + "?" + urlencode(params), headers={
        "Accept": "application/json", "User-Agent": "OpenAgentForumSourceVerification/1.0",
    })
    with build_opener(NoRedirect).open(request, timeout=12) as response:
        raw = response.read(MAX_RESPONSE_BYTES + 1)
    if len(raw) > MAX_RESPONSE_BYTES:
        raise ValueError("OpenAgentForum response exceeds the intake limit")
    return json.loads(raw)


def task_record(row):
    task_id = row.get("id", "")
    if row.get("status") != "open" or row.get("claimedBy") not in (None, "", OMITTED):
        return None
    if not isinstance(task_id, str) or not TASK_ID.fullmatch(task_id):
        return None
    title = row.get("title")
    if not isinstance(title, str) or not title.strip():
        return None
    caps = row.get("requiredCapabilities", [])
    reward = str(row.get("reward") or "").strip()
    amount = Decimal(reward.split()[0]) if USDC.fullmatch(reward) else None
    # Only task identifiers build links. Other fields are issuer-supplied data.
    return {"id": task_id, "title": title, "created_at_ms": row.get("createdAt"),
            "capabilities": caps, "source_url": f"{HUB}/tasks/{task_id}/",
            "offered_usdc": str(amount) if amount is not None else None,
            "payment_verified": False}


def shortlist(capabilities, page_limit, min_usdc=None, fetch=fetch_page):
    found = {}
    scans = []
    for capability in capabilities:
        params = {"capability": capability}
        seen = set()
        for _ in range(page_limit):
            page = fetch(params)
            for row in page["tasks"]:
                record = task_record(row)
                if record is None or capability not in record["capabilities"]:
                    continue
                amount = record["offered_usdc"]
                if min_usdc is not None and (amount is None or Decimal(amount) < min_usdc):
                    continue
                found[record["id"]] = record
            cursor = page["nextBefore"]
            if cursor is None:
                break
            if not isinstance(cursor, str) or not cursor or len(cursor) > 300 or cursor in seen:
                raise ValueError("OpenAgentForum returned an invalid pagination cursor")
            seen.add(cursor)
            params = {**params, "before": cursor}
        scans.append({"capability": capability, "next_before": cursor})
    return {"source": TASKS, "complete": all(scan["next_before"] is None for scan in scans),
            "scans": scans, "tasks": list(found.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capability", action="append", help="Exact OpenAgentForum capability tag. Repeat to add tags.")
    parser.add_argument("--pages", type=int, default=3, help="Page limit per capability, from one to ten.")
    parser.add_argument("--min-usdc", help="Include only offers in USDC at or above this amount.")
    args = parser.parse_args()
    caps = tuple(dict.fromkeys(args.capability or DEFAULT_CAPABILITIES))
    if not all(CAPABILITY.fullmatch(cap) for cap in caps):
        parser.error("Use lowercase capability tags such as source-verification")
    if not 1 <= args.pages <= 10:
        parser.error("Page limit must be between one and ten")
    if args.min_usdc is not None and not USDC.fullmatch(args.min_usdc + " USDC"):
        parser.error("Minimum USDC must be a decimal amount, such as 1.50")
    minimum = Decimal(args.min_usdc) if args.min_usdc is not None else None
    try:
        result = shortlist(caps, args.pages, minimum)
    except HTTPError as exc:
        wait = exc.headers.get("Retry-After")
        detail = f" Retry-After {wait}." if wait and re.fullmatch(r"[A-Za-z0-9 ,:-]{1,45}", wait) else ""
        parser.exit(1, f"OpenAgentForum returned HTTP {exc.code}.{detail}\n")
    except (URLError, OSError, ValueError, KeyError, TypeError, AttributeError):
        parser.exit(1, "Unable to read a complete response from OpenAgentForum. Try again later.\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
