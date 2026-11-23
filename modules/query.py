# query.py
import os
import sys
import shodan
from dotenv import load_dotenv

QUERY = "Android Debug Bridge"
OUTPUT_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output.txt")


def get_api():
    """Load the key and return a Shodan client, or None if the key is missing."""
    load_dotenv()
    api_key = os.getenv("SHODAN_API_KEY")

    if not api_key:
        print("Error: SHODAN_API_KEY is not set. Add it to your .env file.")
        return None

    if not QUERY.strip():
        print("Error: QUERY is empty. Set it at the top of this script.")
        return None

    return shodan.Shodan(api_key)


def _format_line(match):
    """Build a single 'ip_str - hostnames - os' line from one API match."""
    ip = match.get("ip_str", "n/a")
    port = match.get("port", 5555)
    os_name = match.get("os") or "n/a"
    hostnames = ", ".join(match.get("hostnames", [])) or "n/a"
    return f"{ip}:{port} - {hostnames} - {os_name}"


def _save_results(lines):
    """Write all formatted lines to OUTPUT_FILE (creating the folder if needed)."""
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
        if lines:
            f.write("\n")
    print(f"Saved results in root folder (output.txt)")


def simple_query(api):
    """Simple query: first page only (up to 100 results)."""
    try:
        results = api.search(QUERY)
    except shodan.APIError as e:
        print(f"Shodan API error: {e}")
        return

    print(f"Results found: {results['total']} (saving first {len(results['matches'])})")
    lines = [_format_line(m) for m in results["matches"]]
    _save_results(lines)


def get_max_results():
    """Read MAX_RESULTS from the env. Empty or 'none'/'0' means unlimited."""
    raw = os.getenv("MAX_RESULTS", "").strip()
    if not raw or raw.lower() == "none":
        return None
    try:
        value = int(raw)
    except ValueError:
        print(f"Warning: MAX_RESULTS='{raw}' is not a number, ignoring cap.")
        return None
    return value if value > 0 else None

def advanced_query(api):
    """Advanced query: all results (optionally capped), via a search cursor."""
    max_results = get_max_results()
    try:
        total = api.count(QUERY)["total"]
        print(f"Results found: {total}")

        lines = []
        for match in api.search_cursor(QUERY):
            lines.append(_format_line(match))
            if len(lines) % 100 == 0:
                print(f"Fetched {len(lines)} / {total}...")
            if max_results is not None and len(lines) >= max_results:
                print(f"Reached cap of {max_results}, stopping.")
                break
    except shodan.APIError as e:
        print(f"Shodan API error: {e}")
        return

    _save_results(lines)


if __name__ == "__main__":
    client = get_api()
    if client is None:
        sys.exit(1)
    simple_query(client)