"""Check public review endpoints with python check_adsense.py before resubmitting."""
import os
import sys
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

DOMAIN = "geocareergo.com"
CLIENT = os.getenv("ADSENSE_CLIENT_ID", "ca-pub-8219357402972095").strip()
BOTS = ("Google-Display-Ads-Bot", "Mediapartners-Google")
PAGES = ("/", "/career/", "/career/workbook/gis-sample-audit/", "/jobs/",
         "/notes/", "/tests/", "/about/", "/contact/", "/privacy-policy/", "/terms/")


def fetch(path, host="www." + DOMAIN, agent="GeoCareerGo-Review-Check"):
    request = Request("https://" + host + path, headers={"User-Agent": agent})
    print(request.full_url, agent)
    with urlopen(request, timeout=15) as response:
        dest = urlsplit(response.url)
        if (response.status != 200 or dest.scheme != "https" or dest.path != path
                or dest.hostname not in (DOMAIN, "www." + DOMAIN)):
            raise ValueError(f"Unexpected destination {response.url} ({response.status})")
        return response.read().decode("utf-8-sig")


def check():
    for host in (DOMAIN, "www." + DOMAIN):
        if f'name="google-adsense-account" content="{CLIENT}"' not in fetch("/", host):
            raise ValueError(f"Missing or incorrect verification on {host}")
        seller = f"google.com, {CLIENT.removeprefix('ca-')}, DIRECT, f08c47fec0942fa0"
        if seller not in fetch("/ads.txt", host).splitlines():
            raise ValueError(f"Unexpected ads.txt on {host}")

    robots = RobotFileParser()
    robots.parse(fetch("/robots.txt").splitlines())
    sitemap = ElementTree.fromstring(fetch("/sitemap.xml"))
    paths = {urlsplit(loc.text).path for loc in sitemap.findall(".//{*}loc")}
    for path in PAGES:
        if path not in paths:
            raise ValueError(f"Missing sitemap entry for {path}")
        for bot in BOTS:
            if not robots.can_fetch(bot, path):
                raise ValueError(f"robots.txt restricts {bot} on {path}")
        page = fetch(path)
        if "<main" not in page or "adsbygoogle.js" in page or "google-adsense-account" not in page:
            raise ValueError(f"Check public content and ad settings on {path}")
    for bot in BOTS:
        if "field-library" not in fetch("/", agent=bot):
            raise ValueError(f"Unexpected homepage for {bot}")
    print("Public checks passed. Confirm crawler access in AdSense and inspect live listings.")


if __name__ == "__main__":
    try:
        check()
    except (OSError, ValueError, ElementTree.ParseError) as error:
        sys.exit(f"Review blocked: {error}")
