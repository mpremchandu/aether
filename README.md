# AETHER — Chapter 01, M1

A minimal, reproducible deployment foundation for the AETHER platform. This milestone deploys a small FastAPI service to a local Kind cluster. The platform control API is deliberately deferred until the deployment target is proven.

## Prerequisites

- Python 3.12+
- Docker Engine
- `kind`
- `kubectl`

## 1. Run tests locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make test
```

## 2. Build the container image

```bash
make build
```

## 3. Create a local Kubernetes cluster

```bash
make cluster-create
```

If the cluster already exists, skip this step.

## 4. Load the image into Kind and deploy

```bash
make image-load
make deploy
kubectl rollout status deployment/aether-demo --timeout=90s
make status
```

## 5. Verify the running service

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

## Cleanup

```bash
make clean
kind delete cluster --name aether-dev
```

## M1 boundaries

This milestone proves a containerized application can be built, deployed and health-checked on local Kubernetes. It does not yet implement the AETHER deployment API, policy engine, automated rollback, CI/CD or Prometheus integration.
