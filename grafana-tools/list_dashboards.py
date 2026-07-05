#!/usr/bin/env python3
"""List dashboards currently deployed to the configured Grafana instance.

Required env vars:
  GRAFANA_URL        e.g. https://geethasreekathi15.grafana.net
  GRAFANA_API_TOKEN  Service account token (Viewer role or higher)
"""
import os
import sys

import requests

GRAFANA_URL = os.environ["GRAFANA_URL"].rstrip("/")
GRAFANA_API_TOKEN = os.environ["GRAFANA_API_TOKEN"]

HEADERS = {"Authorization": f"Bearer {GRAFANA_API_TOKEN}"}

if __name__ == "__main__":
    try:
        resp = requests.get(f"{GRAFANA_URL}/api/search", headers=HEADERS, params={"type": "dash-db"})
        resp.raise_for_status()
    except requests.HTTPError as e:
        print(f"Grafana API error: {e.response.status_code} {e.response.text}", file=sys.stderr)
        sys.exit(1)

    dashboards = resp.json()
    if not dashboards:
        print("No dashboards deployed.")
    for d in dashboards:
        print(f"{d['title']:<30} uid={d['uid']:<20} {GRAFANA_URL}{d['url']}")
