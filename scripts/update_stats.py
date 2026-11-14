"""Pull the live trees-planted count from plantalifewithgreenbook.org into stats.json.

Run by .github/workflows/update-stats.yml on a schedule. Exits with an error
(leaving stats.json untouched) if the number can't be found, so a layout change
on the other site never wipes out the last good value.
"""
import json
import re
import sys
import unicodedata
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SOURCE_URL = "https://plantalifewithgreenbook.org/"
STATS_FILE = Path(__file__).resolve().parent.parent / "stats.json"

req = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "Mozilla/5.0 (Tahogreen stats sync)"})
with urllib.request.urlopen(req, timeout=30) as res:
    page = res.read().decode("utf-8", errors="replace")

# The banner uses bold Unicode letters ("𝗣𝗹𝗮𝗻𝘁𝗲𝗱"); NFKC turns them back into plain text.
text = unicodedata.normalize("NFKC", page)
match = re.search(r"Mission Million:\s*([\d,]+)\s*Planted", text, re.IGNORECASE)
if not match:
    sys.exit("Could not find the 'Mission Million: N Planted' banner on " + SOURCE_URL)

trees = int(match.group(1).replace(",", ""))

old = json.loads(STATS_FILE.read_text()) if STATS_FILE.exists() else {}
if old.get("treesPlanted") == trees:
    print(f"No change: {trees:,} trees planted")
    sys.exit(0)

STATS_FILE.write_text(json.dumps({
    "treesPlanted": trees,
    "source": SOURCE_URL,
    "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
}, indent=2) + "\n")
print(f"Updated: {trees:,} trees planted")
