#!/usr/bin/env python3
"""Push grafana/provisioning/datasources and grafana/dashboards to a Grafana instance via its HTTP API.

Required env vars:
  GRAFANA_URL            e.g. https://geethasreekathi15.grafana.net
  GRAFANA_API_TOKEN      Service account token (Editor or Admin role)
  AWS_ACCESS_KEY_ID      For the CloudWatch datasource's secureJsonData
  AWS_SECRET_ACCESS_KEY  For the CloudWatch datasource's secureJsonData
"""
import json
import os
import sys
from pathlib import Path

import requests
import yaml

GRAFANA_URL = os.environ["GRAFANA_URL"].rstrip("/")
GRAFANA_API_TOKEN = os.environ["GRAFANA_API_TOKEN"]

HEADERS = {
    "Authorization": f"Bearer {GRAFANA_API_TOKEN}",
    "Content-Type": "application/json",
}

GRAFANA_DIR = Path(__file__).resolve().parent.parent / "grafana"


def deploy_datasources():
    """Returns a map of {uid declared in datasource.yml: actual uid in Grafana}.

    A datasource with the same name (possibly different case, e.g. created once
    by hand via the UI) may already exist under a different uid. Grafana's
    name-uniqueness check is case-insensitive but its by-name lookup endpoint
    is case-sensitive, so we list all datasources and match names ourselves —
    and we never try to rename an existing one (only update its config),
    since even a self-update that changes casing can trip that same check.
    """
    all_ds = requests.get(f"{GRAFANA_URL}/api/datasources", headers=HEADERS)
    all_ds.raise_for_status()
    existing_by_name = {d["name"].lower(): d for d in all_ds.json()}

    config = yaml.safe_load((GRAFANA_DIR / "provisioning" / "datasources" / "datasource.yml").read_text())
    uid_map = {}
    for ds in config["datasources"]:
        match = existing_by_name.get(ds["name"].lower())
        body = {
            "name": match["name"] if match else ds["name"],
            "uid": match["uid"] if match else ds["uid"],
            "type": ds["type"],
            "access": "proxy",
            "isDefault": False,
            "jsonData": ds.get("jsonData", {}),
        }
        if ds["type"] == "cloudwatch":
            body["secureJsonData"] = {
                "accessKey": os.environ["AWS_ACCESS_KEY_ID"],
                "secretKey": os.environ["AWS_SECRET_ACCESS_KEY"],
            }

        if match:
            actual_uid = match["uid"]
            resp = requests.put(f"{GRAFANA_URL}/api/datasources/uid/{actual_uid}", headers=HEADERS, json=body)
            action = "updated"
        else:
            actual_uid = ds["uid"]
            resp = requests.post(f"{GRAFANA_URL}/api/datasources", headers=HEADERS, json=body)
            action = "created"
        resp.raise_for_status()
        uid_map[ds["uid"]] = actual_uid
        print(f"datasource {body['name']} ({actual_uid}): {action}")
    return uid_map


def deploy_dashboards(uid_map):
    for path in sorted((GRAFANA_DIR / "dashboards").glob("*.json")):
        text = path.read_text()
        for declared_uid, actual_uid in uid_map.items():
            text = text.replace(f'"uid": "{declared_uid}"', f'"uid": "{actual_uid}"')
        dashboard = json.loads(text)
        dashboard["id"] = None
        body = {"dashboard": dashboard, "overwrite": True}
        resp = requests.post(f"{GRAFANA_URL}/api/dashboards/db", headers=HEADERS, json=body)
        resp.raise_for_status()
        result = resp.json()
        print(f"dashboard {path.name}: {result['status']} -> {GRAFANA_URL}{result['url']}")


if __name__ == "__main__":
    try:
        uid_map = deploy_datasources()
        deploy_dashboards(uid_map)
    except requests.HTTPError as e:
        print(f"Grafana API error: {e.response.status_code} {e.response.text}", file=sys.stderr)
        sys.exit(1)
