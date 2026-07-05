# grafana-tools

Small scripts to push `grafana/` (datasource + dashboards) to Grafana Cloud via its HTTP API — no manual UI clicking.

## Setup

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r grafana-tools/requirements.txt
```

Create a Grafana Cloud service account token: **Administration → Service accounts → Add service account** (role: `Editor`) → **Add service account token**.

```
export GRAFANA_URL=https://geethasreekathi15.grafana.net
export GRAFANA_API_TOKEN=<service account token>
export AWS_ACCESS_KEY_ID=<iam user access key>
export AWS_SECRET_ACCESS_KEY=<iam user secret key>
```

The AWS credentials need the CloudWatch read policy documented in [../grafana/README.md](../grafana/README.md).

## Usage

```
python3 grafana-tools/deploy_dashboard.py   # creates/updates the CloudWatch datasource + both dashboards
python3 grafana-tools/list_dashboards.py    # confirm what's currently deployed
```

Re-run `deploy_dashboard.py` any time you edit a file under `grafana/` — it's an upsert (updates in place, doesn't duplicate).
