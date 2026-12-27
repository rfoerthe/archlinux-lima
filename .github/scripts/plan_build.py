"""Plan a Lima build without creating a tag or modifying any release."""

import json
import os
import re
import subprocess
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.request import Request, urlopen


def github(path):
    endpoint = f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}"
    return json.loads(subprocess.check_output(["gh", "api", endpoint]))


def read_mirror(url):
    with urlopen(url + ".md5", timeout=30) as response:
        checksum = response.read(256).decode("ascii").strip()
        modified = parsedate_to_datetime(response.headers["Last-Modified"])
    filename = url.rsplit("/", 1)[1]
    match = re.fullmatch(r"([0-9a-fA-F]{32})[ \t]+\*?" + re.escape(filename), checksum)
    if not match:
        raise ValueError("Unexpected rootfs checksum file")
    with urlopen(Request(url, method="HEAD"), timeout=30) as response:
        archive_modified = parsedate_to_datetime(response.headers["Last-Modified"])
    return match[1].lower(), max(modified, archive_modified)


def needs_release(latest, digest, modified):
    # Releases predating this workflow have no checksum in their notes.
    previous = re.search(r"Rootfs MD5 `([0-9a-f]{32})`", latest["body"] or "")
    published = datetime.fromisoformat(latest["published_at"].replace("Z", "+00:00"))
    return modified > published and (not previous or digest != previous[1])


def next_tag(day, refs):
    numbers = []
    for ref in refs:
        match = re.fullmatch(rf"refs/tags/{day}-([0-9]+)", ref["ref"])
        if match:
            numbers.append(int(match[1]))
    return f"{day}-{max(numbers, default=0) + 1:02d}"


def main():
    digest, modified = read_mirror(os.environ["ROOTFS_URL"])
    print(f"Mirror updated {modified.isoformat()}, rootfs MD5 {digest}")
    tag = ""
    if os.getenv("CHECK_UPSTREAM", "").lower() == "true":
        latest = github("releases/latest")
        if not needs_release(latest, digest, modified):
            print(f"No rootfs update since {latest['tag_name']}.")
            return
        day = datetime.now(timezone.utc).strftime("%Y%m%d")
        tag = next_tag(day, github(f"git/matching-refs/tags/{day}-"))
        print(f"New rootfs since {latest['tag_name']}. Proposed tag {tag}.")
    elif os.environ["GITHUB_REF_TYPE"] == "tag":
        tag = os.environ["GITHUB_REF_NAME"]
        if not re.fullmatch(r"[0-9]{8}-[0-9]+", tag):
            raise ValueError("Expected a release tag like 20261202-01")

    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        print(f"md5={digest}", file=output)
        print(f"tag={tag}", file=output)


if __name__ == "__main__":
    main()
