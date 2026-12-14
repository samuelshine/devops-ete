# Text and screenshot order for DevOps_ETE_Samuel_Shine.docx (used by build_doc.py).
# '@name' is a browser screenshot, 'name' is a terminal transcript.

INTRO = [
    'Cats vs Dogs is a small voting site. A Node.js server handles votes, Redis stores them '
    'from part 1.b onwards, and the app exposes /healthz, /readyz and Prometheus metrics at /metrics. '
    'Everything runs on Docker Desktop Kubernetes (v1.34, three nodes).',
    'Question 1 uses the namespace cats-dogs with plain kubectl. The Helm release, the CI/CD pipeline and '
    'the monitoring use cats-dogs-prod. Jenkins deploys to its own namespace, cats-dogs-jenkins.',
]

CONTENT = [
    ('h1', 'Question 1.a: Kubernetes deployment'),

    ('q', '1.a.1', 'Deployment with two replicas'),
    ('p', 'k8s/01-deployment.yaml runs samuelshine/cats-vs-dogs:1.0.0 with replicas: 2, readiness and liveness '
          'probes, and a RollingUpdate strategy that adds one pod at a time and never drops below the desired count.'),
    ('shot', 'y-deployment', 'Deployment YAML.'),
    ('shot', '1a1-apply-deploy', 'Deployment applied; two pods running on two worker nodes.'),

    ('q', '1.a.2', 'Service'),
    ('p', 'k8s/02-service.yaml is a NodePort Service (port 80 to container port 3000, node port 30110). '
          'It sends traffic to every ready pod with the label app=cats-vs-dogs.'),
    ('shot', 'y-service', 'Service YAML.'),
    ('shot', '1a2-service', 'Service, its endpoints and a NodePort test from inside the cluster.'),
    ('note', 'Docker Desktop runs its nodes as containers and does not publish node ports to macOS. '
             'The NodePort is tested from a pod, and the browser uses kubectl port-forward on port 8110.'),
    ('shot', '@1a-app-v1', 'Version 1.0.0 open in the browser through the Service.'),
    ('note', 'Votes are stored per pod at this stage, so the totals depend on which pod answers. '
             'They become shared once Redis arrives in part 1.b.'),

    ('q', '1.a.3', 'CPU and memory requests and limits'),
    ('p', 'Each container requests 100m CPU and 64Mi memory and is capped at 250m CPU and 128Mi. '
          'Requests lower than limits put the pods in the Burstable QoS class.'),
    ('shot', '1a3-resources', 'Requests and limits on the Deployment and on each pod.'),

    ('q', '1.a.4', 'Scaling from two to four replicas'),
    ('p', 'A traffic Job (k8s/traffic-job.yaml, 8 simulated users) sent votes to the Service while the Deployment '
          'was scaled from 2 to 4 replicas. The two new pods were ready within seconds and none of the 54,554 requests failed.'),
    ('shot', '1a4-scale', 'Scaled to four replicas under simulated traffic, zero failed requests.'),

    ('q', '1.a.5', 'Rolling update to a new image'),
    ('p', 'kubectl set image moved the Deployment to 2.0.0, which adds a "who is ahead" sticker and a live feed of '
          'recent votes. The traffic Job ran again during the update.'),
    ('shot', '1a5-rolling', 'Image changed to 2.0.0 and the rollout completes.'),
    ('shot', '1a5-watch', 'Pod watch: each new pod is ready before an old one stops.'),
    ('note', 'The first attempt lost 29 of about 50,000 requests because old pods stopped before the Service '
             'removed them. A 5-second preStop sleep fixed it; the run shown here had no failures.'),

    ('q', '1.a.6', 'Deployment status and access after the update'),
    ('p', 'All 51,026 requests sent during the update succeeded. The rollout history shows revision 2, all four pods '
          'belong to the new ReplicaSet, the old one is scaled to 0, and the site reports version 2.0.0.'),
    ('shot', '1a6-verify', 'Traffic result, rollout history, deployments, pods and ReplicaSets.'),
    ('shot', '@1a-app-v2', 'Version 2.0.0 live with the new sticker and vote feed.'),

    ('h1', 'Question 1.b: Jobs, configuration and Helm'),

    ('q', '1.b.1', 'Job: one-time background task'),
    ('p', 'seed-votes loads the launch poll results (120 cats, 95 dogs) into Redis. It uses HSETNX, so a second '
          'run never overwrites real votes.'),
    ('shot', 'y-job', 'Job YAML.'),
    ('shot', '1b1-job', 'Job completed and Redis now holds the seeded votes.'),

    ('q', '1.b.2', 'CronJob: scheduled clean-up'),
    ('p', 'cleanup-recent-votes runs every 2 minutes and trims the recent-votes list in Redis to the newest 20 entries. '
          'Its first run cut the list from 30 to 20.'),
    ('shot', 'y-cronjob', 'CronJob YAML.'),
    ('shot', '1b2-cronjob-run', 'kubectl get cronjobs and jobs, plus the clean-up log.'),

    ('q', '1.b.3', 'ConfigMap injected into the pod'),
    ('p', 'cats-vs-dogs-config holds the title, the poll question, the environment name and the Redis address. '
          'k8s/13-deployment-config-patch.yaml adds it to the container with envFrom, so settings change without a new image. '
          'Redis itself is deployed from k8s/12-redis.yaml.'),
    ('shot', 'y-configmap', 'ConfigMap YAML.'),
    ('shot', '1b3-configmap', 'ConfigMap applied.'),
    ('shot', '1b3-inject', 'Deployment patched; the pod sees every ConfigMap key.'),
    ('shot', '@1b-app-redis', 'Votes now stored in Redis and shared by all pods.'),

    ('q', '1.b.4', 'Secret for the database credential'),
    ('p', 'cats-vs-dogs-db holds DB_USER and REDIS_PASSWORD. The committed YAML has only a placeholder. The real Secret '
          'is created from a git-ignored file, so the password is never in Git or in a command line. Redis reads it to '
          'set requirepass, and the app gets it through secretKeyRef.'),
    ('shot', 'y-secret', 'Secret YAML with a placeholder instead of the password.'),
    ('shot', '1b4-secret', 'Secret created from a file; the pod reads it without printing it.'),

    ('q', '1.b.5', 'Helm chart and upgrade after a configuration change'),
    ('p', 'chart/cats-vs-dogs packages the app, Redis, the ConfigMap, the Secret, the seed Job (a post-install hook) '
          'and the CronJob. It was installed as release cats-vs-dogs in cats-dogs-prod.'),
    ('shot', 'y-chart', 'Chart directory and values.yaml.'),
    ('shot', '1b5-chart', 'Chart passes helm lint.'),
    ('shot', '1b5-install', 'Release installed at revision 1; seed hook completed.'),
    ('shot', '@1b-helm-v1', 'Helm release in the browser with the original question.'),
    ('p', 'chart/prod-values.yaml changes config.question. helm upgrade with that file updates the ConfigMap, and a '
          'checksum annotation on the pod template restarts the pods so they read the new value.'),
    ('note', 'helm --set splits values on commas, and the new question contains one, so the value went into a values file.'),
    ('shot', '1b5-upgrade', 'Upgrade with prod-values.yaml; ConfigMap changed and pods replaced.'),
    ('shot', '1b5-history', 'helm list and helm history show revision 2.'),
    ('shot', '@1b-helm-v2', 'New poll question live after the upgrade.'),

    ('h1', 'Question 2.a: CI/CD pipeline'),
    ('p', 'GitHub Actions (.github/workflows/cicd.yml) is the main pipeline. The Jenkinsfile runs the same stages on '
          'Jenkins as a second path. Both push to Docker Hub as docker.io/samuelshine/cats-vs-dogs.'),

    ('q', '2.a.1', 'Trigger on push'),
    ('p', 'The workflow runs on every push to main that changes app/, chart/ or the workflow itself. Jenkins polls '
          'GitHub every minute, since it has no public URL for a webhook. Pushing v2.1.0 (commit b95840b) started both.'),
    ('shot', 'y-workflow-1', 'Workflow part 1: push trigger, build and test jobs.'),
    ('shot', 'y-workflow-2', 'Workflow part 2: publish and deploy jobs.'),
    ('shot', '2a1-push', 'Pushing v2.1.0 starts a workflow run with event push.'),
    ('shot', '@gh-actions', 'Actions history, including the two early failures fixed below.'),

    ('q', '2.a.2', 'Build stage'),
    ('p', 'The build job installs dependencies with npm ci and builds the image. The tag is the app version plus '
          'the short commit hash: 2.1.0-b95840b.'),
    ('shot', '2a2-build-log', 'Build job log: npm ci and the Docker build stages.'),

    ('q', '2.a.3', 'Test stage'),
    ('p', 'The test job runs six unit tests, then starts the built image and checks /healthz, the version in '
          '/api/state, a vote and /metrics. Nothing is published if this job fails.'),
    ('shot', '2a3-test-log', 'Six unit tests pass and the image smoke test passes.'),

    ('q', '2.a.4', 'Publish to a container registry'),
    ('p', 'The publish job logs in to Docker Hub with repository secrets and pushes the image for amd64 and arm64, '
          'tagged 2.1.0-b95840b and latest.'),
    ('shot', '2a4-publish-log', 'Image pushed to Docker Hub for two platforms.'),
    ('shot', '@dockerhub-tags', 'Docker Hub tags: latest and 2.1.0-b95840b.'),

    ('q', '2.a.5', 'Deploy to Kubernetes'),
    ('p', 'The deploy job runs on a self-hosted runner on the Mac that hosts the cluster. It runs helm upgrade with '
          'the new tag, waits for the rollout and checks the version from inside the cluster.'),
    ('shot', '2a5-deploy-log', 'Deploy job: Helm revision 4 rolled out with the new image.'),

    ('q', '2.a.6', 'Successful run and the updated app'),
    ('p', 'Run #3 passed all four jobs in 2 minutes 31 seconds. The Deployment now runs 2.1.0-b95840b, and the site '
          'shows the new total-votes sticker.'),
    ('shot', '@gh-run', 'Run #3: build, test, publish and deploy all passed.'),
    ('shot', '2a6-k8s', 'Helm history, Deployment image and pods after the pipeline.'),
    ('shot', '@2a-before', 'Before: version 2.0.0-018aa26.'),
    ('shot', '@2a-after', 'After: version 2.1.0-b95840b with the total-votes sticker.'),
    ('note', 'Run #1 failed at Test: "node --test test/" works on Node 26 but not Node 22, so the script now uses a glob. '
             'The deploy job then failed because the runner folder path had spaces; it was moved to ~/devops-ete-runner.'),
    ('p', 'The same push on Jenkins: build #2 was started by the SCM change, ran every stage in 38 seconds and deployed '
          '2.1.0-jenkins-2 to cats-dogs-jenkins.'),
    ('shot', 'y-jenkinsfile', 'Jenkinsfile: poll trigger and the six stages.'),
    ('shot', '@jenkins-job', 'Jenkins stage view: builds #1 and #2 passed.'),
    ('shot', '@jenkins-b2', 'Build #2 was started by an SCM change.'),
    ('shot', '2a-jenkins', 'Jenkins console: tests, push, deploy and version check.'),

    ('h1', 'Question 2.b: Monitoring and alerting'),

    ('q', '2.b.1', 'Prometheus and exporters'),
    ('p', 'kube-prometheus-stack runs in the monitoring namespace. The app exports its own metrics with prom-client, '
          'and a ServiceMonitor makes Prometheus scrape /metrics every 15 seconds. CPU and memory come from cAdvisor, '
          'and pod and replica counts come from kube-state-metrics.'),
    ('shot', 'y-prom-values', 'kube-prometheus-stack values used for the install.'),
    ('shot', '2b0-stack', 'Monitoring release and its pods.'),
    ('shot', '2b1-servicemonitor', 'ServiceMonitor for the app.'),
    ('shot', '2b1-promconfig', 'Scrape job that the operator generated in prometheus.yaml.'),
    ('shot', '@prom-targets', 'Both app pods are up as Prometheus targets.'),

    ('q', '2.b.2', 'Alert rules and Alertmanager'),
    ('p', 'A PrometheusRule defines four alerts. CatsVsDogsDown fires when no app pod is up for 30 seconds. '
          'CatsVsDogsHighCPU and CatsVsDogsHighMemory fire above 80% of the limit for a minute, and '
          'CatsVsDogsPodRestarting fires on repeated restarts. An AlertmanagerConfig sends them, and their resolved '
          'messages, to the operations team inbox, a webhook receiver running in the cluster.'),
    ('shot', 'y-rules', 'Alert rules.'),
    ('shot', 'y-amconfig', 'Alertmanager route and webhook receiver.'),
    ('shot', '@prom-rules-ok', 'Rules loaded in Prometheus, all inactive at the start.'),

    ('q', '2.b.3', 'Grafana dashboard'),
    ('p', 'The Cats vs Dogs dashboard is loaded from a ConfigMap. It shows pods available, request rate, CPU and memory '
          'per pod against their limits, p95 latency, votes per minute and active alerts.'),
    ('shot', '@grafana-final', 'Dashboard after both simulations, with the spike and the outage visible.'),

    ('q', '2.b.4', 'Simulated problems, alerts and analysis'),
    ('p', 'Simulation 1, high traffic: the traffic-spike Job sent 32 users at the app for 5 minutes, each request '
          'also asking for 400 ms of CPU work.'),
    ('shot', '2b4-spike', 'Spike: pods at the CPU limit, probes failing, slow responses.'),
    ('note', 'The first spike only reached 60 to 77% of the limit and never held 80% for a minute. '
             'The kernel was throttling the pods in about 77% of CPU periods, so HighCPU also fires on throttling above 50%.'),
    ('shot', '@prom-cpu-firing', 'CatsVsDogsHighCPU and CatsVsDogsPodRestarting firing.'),
    ('shot', '@am-spike', 'Alertmanager groups both alerts for the ops-inbox receiver.'),
    ('shot', '@inbox-spike', 'Notifications delivered to the operations team inbox.'),
    ('shot', '@grafana-spike', 'During the spike: CPU at limit, latency up, requests down.'),
    ('p', 'Simulation 2, outage: the Deployment was scaled to 0 replicas, then back to 2.'),
    ('shot', '2b4-outage', 'Scaled to zero; the Service has no endpoints and requests fail.'),
    ('shot', '@prom-down-firing', 'CatsVsDogsDown firing in Prometheus.'),
    ('shot', '@am-down', 'Critical CatsVsDogsDown alert in Alertmanager.'),
    ('shot', '@grafana-down', 'Dashboard during the outage: no pods available.'),
    ('shot', '2b4-restore', 'Replicas restored; the inbox shows every firing and resolved message.'),
    ('observed', ),
]

OBSERVED = [
    'Under the spike both pods hit their 250m CPU limit. Node.js runs requests on one thread, so '
    'the CPU work blocked everything else, including the health checks. Liveness probes timed out and Kubernetes '
    'restarted each pod twice, readiness probes took pods out of the Service, and for a while only one pod was available. '
    'Throughput fell from about 90 to about 5 requests per second, p95 latency rose to about 800 ms, a simple /api/state '
    'call took 7.7 seconds, and 1,679 of 5,517 spike requests failed. This matches the reported problem: the app slows down '
    'and drops out during heavy traffic. HighCPU and PodRestarting reached the inbox within about 2 minutes and resolved '
    'about a minute after the load stopped.',
    'During the outage the Service had no endpoints and every request failed. CatsVsDogsDown went from pending to firing '
    'after 30 seconds and the critical notification reached the inbox; it resolved once the two pods came back.',
    'Fixes suggested by the data: a HorizontalPodAutoscaler on CPU, a higher CPU limit, and a liveness probe with a '
    'longer timeout so a busy pod is not restarted while it is still working.',
]
