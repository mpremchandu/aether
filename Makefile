IMAGE := aether-demo:0.1.0
CLUSTER := aether-dev

.PHONY: test build cluster-create image-load deploy status port-forward clean

test:
	python -m pytest -q

build:
	docker build -t $(IMAGE) .

cluster-create:
	kind create cluster --name $(CLUSTER) --wait 60s

image-load:
	kind load docker-image $(IMAGE) --name $(CLUSTER)

deploy:
	kubectl apply -f k8s/

status:
	kubectl get deployment,pods,svc -l app.kubernetes.io/name=aether-demo

port-forward:
	kubectl port-forward service/aether-demo 8080:80

clean:
	kubectl delete -f k8s/ --ignore-not-found=true
