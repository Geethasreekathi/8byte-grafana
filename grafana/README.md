# Grafana dashboards

Dashboard-as-code for this project's infra. Contains provisioning config only — no Grafana server, no new AWS infra. Drop this folder into any Grafana instance to get two dashboards backed by CloudWatch (metrics AWS already collects for the resources in [terraform](../terraform), no exporters required):

- **Infrastructure** ([dashboards/infrastructure.json](dashboards/infrastructure.json)) — app EC2 CPU utilization (`AWS/EC2` on the app Auto Scaling group), RDS CPU utilization (`AWS/RDS`).
- **Application** ([dashboards/application.json](dashboards/application.json)) — app request rate (`AWS/ApplicationELB` RequestCount), database request rate (`AWS/RDS` DatabaseConnections — CloudWatch doesn't expose Postgres query throughput directly without Performance Insights/Enhanced Monitoring, so active connection count is used as the closest built-in proxy for DB request volume).

## Using it

1. Point Grafana's provisioning path at this folder's `provisioning/` directory (e.g. mount it to `/etc/grafana/provisioning` and `dashboards/` to `/var/lib/grafana/dashboards`, or copy into an existing Grafana's provisioning dirs).
2. Grafana needs AWS credentials with at least `cloudwatch:ListMetrics`, `cloudwatch:GetMetricData`, `cloudwatch:GetMetricStatistics`, and `tag:GetResources` (the datasource in [provisioning/datasources/datasource.yml](provisioning/datasources/datasource.yml) uses `authType: default`, i.e. the standard AWS credential chain — env vars, instance profile, or `~/.aws/credentials`).
3. Open each dashboard and set the template variables at the top:
   - `region` — defaults to `us-east-1` (matches `terraform/variables.tf`'s default).
   - `environment` — defaults to `dev` (matches `terraform/variables.tf`'s default); change if you deployed with a different `environment` value.
   - `loadbalancer` (Application dashboard only) — the ALB's CloudWatch dimension value, not its name. Get it with:
     ```
     aws elbv2 describe-load-balancers --names "$environment-app-alb" \
       --query 'LoadBalancers[0].LoadBalancerArn' --output text | cut -d'/' -f2-
     ```
