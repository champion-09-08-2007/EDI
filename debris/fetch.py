import requests

from config import CELESTRAK_BASE_URL


def fetch_tle_group(group_name):
    response = requests.get(
        CELESTRAK_BASE_URL,
        params={"GROUP": group_name, "FORMAT": "tle"},
        timeout=30,
    )
    response.raise_for_status()

    if "No GP data found" in response.text:
        raise RuntimeError(f"CelesTrak returned no data for group '{group_name}'")

    lines = [line for line in response.text.splitlines() if line.strip()]
    records = []
    for index in range(0, len(lines) - 2, 3):
        name, line1, line2 = lines[index].strip(), lines[index + 1], lines[index + 2]
        if line1.startswith("1 ") and line2.startswith("2 "):
            records.append((name, line1, line2))

    if not records:
        raise RuntimeError(f"Could not parse any TLE records for group '{group_name}'")

    return records
