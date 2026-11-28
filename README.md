# Task Manager: End-to-End DevOps Pipeline

Capstone project for **DevOps & Automation Lab (ENSP461)**, B.Tech CSE (AI & ML), KR Mangalam University.

**Author:** [Your Name], [Roll Number]

A small Flask Task Manager application delivered through a complete DevOps pipeline: Git, Jenkins, Docker, Kubernetes, Ansible, Terraform, Prometheus and Grafana, Fluentd, security practices, Blue-Green deployment and GitOps with Argo CD.

## Architecture

```
Developer -> GitHub -> Jenkins -> Docker -> Kubernetes -> Monitoring -> Logging -> End User
```

1. The developer pushes code to GitHub (branches: `main`, `dev`, `feature-login`).
2. Jenkins polls GitHub every minute and runs the pipeline: Checkout, Build, Test, Secure Credentials, Package.
3. Docker builds a non-root image; Docker Compose runs the app with Fluentd.
4. Kubernetes runs the app (Deployment, Service, ConfigMap, Secret, PVC). Blue-Green and Argo CD manage releases.
5. Ansible and Terraform automate configuration and provisioning.
6. Prometheus and Grafana monitor the system; Fluentd collects logs.

## Application

Python Flask with SQLite and a Bootstrap interface.

| Feature | Details |
|---|---|
| Login | Session login (`admin` / `admin123`, demo only) |
| CRUD | Add, mark done, delete tasks |
| Database | SQLite (`DB_PATH`, stored on a volume in containers) |
| REST API | `GET /api/tasks`, `POST /api/tasks`, `PUT /api/tasks/<id>`, `DELETE /api/tasks/<id>` |
| Error handling | JSON errors for 400 and 404 |
| Operations | `/health` for health checks, `/metrics` for Prometheus |

## Repository Structure

```
taskmanager/
├── app.py                       Flask application
├── test_app.py                  pytest tests
├── requirements.txt             Python dependencies
├── Dockerfile                   Secure image (non-root, healthcheck)
├── .dockerignore
├── docker-compose.yml           App + Fluentd
├── docker-compose.monitoring.yml  Prometheus, Grafana, node-exporter, cAdvisor
├── Jenkinsfile                  CI pipeline
├── jenkins/Dockerfile           Jenkins image with Python and Docker CLI
├── k8s/
│   ├── app.yaml                 ConfigMap, Secret, PVC, Deployment, Service
│   ├── rbac.yaml                ServiceAccount, Role, RoleBinding
│   ├── blue-green.yaml          Blue and green Deployments + Service
│   ├── switch-to-green.yaml
│   └── switch-to-blue.yaml
├── ansible/
│   ├── inventory.ini
│   ├── install_docker.yml
│   ├── install_kubernetes.yml
│   ├── deploy_app.yml
│   └── configure.yml
├── terraform/
│   ├── main.tf, variables.tf, outputs.tf
│   └── modules/app_container/   Reusable module
├── monitoring/
│   ├── prometheus.yml
│   └── grafana/                 Provisioned data source and dashboard
├── fluentd/fluent.conf
├── gitops/app.yaml              Manifests watched by Argo CD
└── argocd/application.yaml      Argo CD Application
```

## Prerequisites (Windows)

Git, Python 3.9+, VS Code, and Docker Desktop with Kubernetes enabled.

## Run the Application

### 1. Locally with Python

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe app.py
.\venv\Scripts\python.exe -m pytest
```

Open http://localhost:5000

### 2. With Docker Compose

Create a `.env` file (it is excluded from Git) with your own secret key:

```
SECRET_KEY=replace-with-a-long-random-string
```

Then:

```powershell
docker compose up -d --build
docker ps
```

### 3. On Kubernetes

```powershell
kubectl apply -f k8s/app.yaml
kubectl get pods
kubectl port-forward service/taskmanager-service 8081:5000
```

Open http://localhost:8081

| Demo | Commands |
|---|---|
| Scaling | `kubectl scale deployment taskmanager --replicas=4` |
| Rolling update | `docker build -t taskmanager:2.0 .` then `kubectl set image deployment/taskmanager web=taskmanager:2.0` |
| Rollback | `kubectl rollout undo deployment/taskmanager` |

## CI with Jenkins

Run Jenkins in Docker:

```powershell
docker build -t my-jenkins jenkins
docker run -d --name jenkins -p 8080:8080 -p 50000:50000 -u root -v jenkins_home:/var/jenkins_home -v /var/run/docker.sock:/var/run/docker.sock my-jenkins
```

Create a Pipeline job from SCM pointing at this repository (branch `main`, script path `Jenkinsfile`) with **Poll SCM** set to `* * * * *`. The pipeline reads a Secret text credential with the ID `flask-secret-key`.

## Configuration Management (Ansible)

Ansible runs inside a Linux container against localhost:

```powershell
docker run --rm -v "${PWD}:/project" -w /project/ansible python:3.11-slim bash -c "pip install -q ansible && ansible-playbook -i inventory.ini install_docker.yml install_kubernetes.yml deploy_app.yml configure.yml"
```

## Infrastructure as Code (Terraform)

Terraform creates the app container using variables, outputs and a module:

```powershell
docker run --rm -v "${PWD}:/project" -v /var/run/docker.sock:/var/run/docker.sock -w /project/terraform hashicorp/terraform:1.9 init
docker run --rm -v "${PWD}:/project" -v /var/run/docker.sock:/var/run/docker.sock -w /project/terraform hashicorp/terraform:1.9 apply -auto-approve
```

The container is available at http://localhost:5001. Replace `apply -auto-approve` with `destroy -auto-approve` to remove it.

## Monitoring and Logging

```powershell
docker compose up -d --build
docker compose -f docker-compose.monitoring.yml up -d
docker logs fluentd --tail 20
```

## Security

- Non-root container user, `HEALTHCHECK`, slim base image and `.dockerignore`.
- Secrets kept out of Git (`.env`), in a Kubernetes Secret and in Jenkins Credentials (masked in logs).
- Kubernetes RBAC: `kubectl apply -f k8s/rbac.yaml`, then `kubectl auth can-i list pods --as=system:serviceaccount:default:taskmanager-sa`.

## Blue-Green Deployment

```powershell
docker build -t taskmanager:bg .
kubectl apply -f k8s/blue-green.yaml
kubectl apply -f k8s/switch-to-green.yaml
kubectl apply -f k8s/switch-to-blue.yaml
kubectl port-forward service/taskmanager-bg-service 8083:5000
```

The page shows a blue or green banner depending on which version the Service selects. Start a new port-forward after each switch.

## GitOps (Argo CD)

```powershell
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl apply -f argocd/application.yaml
kubectl port-forward svc/argocd-server -n argocd 8090:443
```

Argo CD deploys the `gitops` folder to the `gitops-demo` namespace with automated sync, prune and self-heal. Change a file in `gitops/`, push it, and the cluster follows.

## Ports

| Service | URL or port |
|---|---|
| Task Manager (Docker) | http://localhost:5000 |
| Task Manager (Kubernetes, port-forward) | http://localhost:8081 |
| Kubernetes NodePort | 30007 (Blue-Green: 30008) |
| Jenkins | http://localhost:8080 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 (`admin` / `admin123`) |
| cAdvisor | http://localhost:8082 |
| Terraform container | http://localhost:5001 |
| Argo CD | https://localhost:8090 |

## Future Scope

SonarQube quality gate, Helm charts, Ingress, cloud deployment (AWS, Azure or GCP), Horizontal Pod Autoscaler, Alertmanager notifications, ELK stack, Canary deployment, PostgreSQL and an image registry.

## Notes

All credentials in this repository are demo values for a lab project. Do not reuse them in production.
