# DevOps ETE: Cats vs Dogs on Kubernetes

Samuel Shine, 2547149, MCA, Christ University. Documentation: `DevOps_ETE_Samuel_Shine.pdf`.

A Cats vs Dogs voting app (Node.js + Redis) deployed to Docker Desktop Kubernetes, packaged with Helm,
shipped by GitHub Actions and Jenkins to Docker Hub (`samuelshine/cats-vs-dogs`) and monitored with
Prometheus, Alertmanager and Grafana.

| Question | Files |
|---|---|
| 1.a Deployment, Service, resources, scaling, rolling update | `k8s/00-namespace.yaml`, `k8s/01-deployment.yaml`, `k8s/02-service.yaml`, `k8s/traffic-job.yaml` |
| 1.b Job, CronJob, ConfigMap, Secret, Helm | `k8s/10-secret.yaml` … `k8s/15-cronjob-cleanup.yaml`, `chart/cats-vs-dogs/`, `chart/prod-values.yaml` |
| 2.a CI/CD | `.github/workflows/cicd.yml` (GitHub Actions), `Jenkinsfile` + `jenkins/` (Jenkins) |
| 2.b Monitoring | `monitoring/` (Prometheus values, ServiceMonitor, alert rules, Alertmanager config, Grafana dashboard, load test) |

App code is in `app/` (`src/app.js` API and metrics, `src/inbox.js` alert inbox, `scripts/` seed, clean-up and traffic tools).

## Run

```sh
kubectl apply -f k8s/00-namespace.yaml -f k8s/01-deployment.yaml -f k8s/02-service.yaml
kubectl -n cats-dogs port-forward svc/cats-vs-dogs 8110:80          # http://localhost:8110

helm install cats-vs-dogs chart/cats-vs-dogs -n cats-dogs-prod --create-namespace \
  --set db.password=$REDIS_PASSWORD
helm upgrade cats-vs-dogs chart/cats-vs-dogs -n cats-dogs-prod --reuse-values -f chart/prod-values.yaml

kubectl apply -f monitoring/                                         # needs kube-prometheus-stack
```

No real password is committed: the Secret file holds a placeholder and the value is passed at deploy time.
