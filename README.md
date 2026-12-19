# AETHER — Chapter 01: Kubernetes Foundation & Observability

A minimal, reproducible deployment foundation for the AETHER platform. AETHER currently deploys a FastAPI service to a local Kind cluster and provides application observability through Prometheus and Grafana.

The platform control API is deliberately deferred until the deployment foundation and observability capabilities are established.

## Prerequisites

- Python 3.12+
- Docker Engine
- `kind`
- `kubectl`

## M1 — Kubernetes Deployment Foundation

### 1. Run tests locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make test
```

### 2. Build the container image

```bash
make build
```

### 3. Create a local Kubernetes cluster

```bash
make cluster-create
```

If the cluster already exists, skip this step.

### 4. Load the image into Kind and deploy

```bash
make image-load
make deploy
kubectl rollout status deployment/aether-demo --timeout=90s
make status
```

### 5. Verify the running service

In terminal 1:

```bash
make port-forward
```

In terminal 2:

```bash
curl --fail http://127.0.0.1:8080/healthz
curl --fail http://127.0.0.1:8080/
```

Expected health response:

```json
{"status":"ok"}
```

## M2 — Application Observability

M2 introduces application-level Prometheus instrumentation and a monitoring stack deployed inside the Kind cluster.

### 1. Application metrics

The FastAPI application exposes metrics at:

```text
/metrics
```

The application tracks:

- `aether_http_requests_total` — total HTTP requests, labelled by method, route and status code.
- `aether_http_request_duration_seconds` — HTTP request duration histogram.
- `aether_http_requests_in_progress` — number of currently active HTTP requests.

The metrics middleware excludes `/metrics` scraping requests from application traffic metrics.

### 2. Deploy Prometheus

```bash
kubectl apply -f monitoring/prometheus/
kubectl rollout status deployment/prometheus -n monitoring
```

Prometheus scrapes the AETHER application metrics endpoint every 15 seconds.

The scrape target is configured using the Kubernetes service DNS name:

```text
aether-demo.default.svc.cluster.local:80
```

Prometheus is available internally at:

```text
http://prometheus.monitoring.svc.cluster.local:9090
```

### 3. Deploy Grafana

```bash
kubectl apply -f monitoring/grafana/
kubectl rollout status deployment/grafana -n monitoring
```

Grafana is available internally at:

```text
http://grafana.monitoring.svc.cluster.local:3000
```

### 4. Access the monitoring dashboards

Forward the Grafana service port:

```bash
kubectl port-forward -n monitoring svc/grafana 3000:3000
```

Open:

```text
http://127.0.0.1:3000
```

The AETHER dashboard is configured with Prometheus as its data source.

Dashboard panels:

1. HTTP Request Rate by Route
2. HTTP Request Latency (p95)
3. HTTP Response Status Codes
4. Active HTTP Requests

Prometheus can also be accessed locally:

```bash
kubectl port-forward -n monitoring svc/prometheus 9090:9090
```

Open:

```text
http://127.0.0.1:9090
```

### 5. Example Prometheus queries

HTTP request rate by route:

```promql
sum by (route) (rate(aether_http_requests_total[5m]))
```

95th percentile request latency:

```promql
histogram_quantile(
  0.95,
  sum by (le, route) (
    rate(aether_http_request_duration_seconds_bucket[5m])
  )
)
```

HTTP response status codes:

```promql
sum by (status_code) (rate(aether_http_requests_total[5m]))
```

Active requests:

```promql
aether_http_requests_in_progress
```

### 6. Observability validation

M2 included a controlled HTTP 500 failure simulation.

The temporary test endpoint generated an HTTP 500 response. The application metrics and Prometheus confirmed that the failure was recorded, and Grafana displayed the corresponding response status series.

The temporary endpoint was subsequently removed.

The clean application image was rebuilt and redeployed. Final validation confirmed:

- `/healthz` returned HTTP 200.
- The removed test endpoint returned HTTP 404.
- The application tests passed.
- Prometheus successfully scraped application metrics.
- Prometheus and Grafana deployments were running in the monitoring namespace.

## Testing and Kubernetes Validation

Run the application tests:

```bash
.venv/bin/python -m pytest -v
```

Check deployments:

```bash
kubectl get deployments -A
```

Check monitoring resources:

```bash
kubectl get pods,services -n monitoring
```

Validate the Kubernetes manifests:

```bash
kubectl apply --dry-run=client -f k8s/deployment.yaml
kubectl apply --dry-run=client -f monitoring/prometheus/
kubectl apply --dry-run=client -f monitoring/grafana/
```

## Cleanup

Remove the monitoring stack:

```bash
kubectl delete -f monitoring/grafana/
kubectl delete -f monitoring/prometheus/
```

Remove the application deployment:

```bash
make clean
```

To delete the entire local Kind cluster:

```bash
kind delete cluster --name aether-dev
```

## Current Limitations

- Prometheus and Grafana currently use Kubernetes `emptyDir` volumes. Monitoring data and Grafana state are therefore ephemeral across pod recreation.
- Grafana's Prometheus data source and dashboard were configured manually rather than provisioned declaratively.
- This is a local development and learning environment, not a production-hardened monitoring platform.

## Milestone Boundaries

**M1 — Kubernetes Foundation**

Established the FastAPI application, container image, Kind deployment, Kubernetes service, health checks, resource constraints and container security configuration.

**M2 — Observability**

Added Prometheus application instrumentation, Kubernetes monitoring deployments, Grafana dashboards and controlled failure validation.

**Future milestones**

GitOps, automated deployment reconciliation, CI/CD, platform control API, policy enforcement and automated rollback are future development objectives.
