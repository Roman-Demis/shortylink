# ShortyLink - Deployment Instructions

## Docker Build & Push Commands

Follow these instructions to build and push the Docker images to Docker Hub.

### Prerequisites

1. **Docker Hub Account**: Create an account at [hub.docker.com](https://hub.docker.com)
2. **Docker Installed**: Ensure Docker is installed on your system
3. **Docker Login**: Log in to Docker Hub from the command line:
   ```bash
   docker login
   ```
   Enter your Docker Hub username and password when prompted.

---

### Step 1: Build and Push Frontend Image

Navigate to the `frontend` directory and build the Docker image:

```bash
cd frontend
docker build -t YOUR_DOCKERHUB_USERNAME/shorty-frontend:v1 .
docker push YOUR_DOCKERHUB_USERNAME/shorty-frontend:v1
```

**Replace `YOUR_DOCKERHUB_USERNAME`** with your actual Docker Hub username.

**Example**:
```bash
cd frontend
docker build -t johndoe/shorty-frontend:v1 .
docker push johndoe/shorty-frontend:v1
```

---

### Step 2: Build and Push API Image

Navigate to the `api` directory and build the Docker image:

```bash
cd ../api
docker build -t YOUR_DOCKERHUB_USERNAME/shorty-api:v1 .
docker push YOUR_DOCKERHUB_USERNAME/shorty-api:v1
```

**Replace `YOUR_DOCKERHUB_USERNAME`** with your actual Docker Hub username.

**Example**:
```bash
cd ../api
docker build -t johndoe/shorty-api:v1 .
docker push johndoe/shorty-api:v1
```

---

### Step 3: Update Kubernetes Deployment Files

After pushing the images, update the Kubernetes deployment files to reference your Docker Hub images:

1. Open `kubernetes/05-api-deployment.yaml`
2. Replace `YOUR_DOCKERHUB_USERNAME/shorty-api:v1` with your actual image name
3. Open `kubernetes/07-frontend-deployment.yaml`
4. Replace `YOUR_DOCKERHUB_USERNAME/shorty-frontend:v1` with your actual image name

**Example**:
```yaml
# In 05-api-deployment.yaml
image: johndoe/shorty-api:v1

# In 07-frontend-deployment.yaml
image: johndoe/shorty-frontend:v1
```

---

### Step 4: Deploy to Kubernetes

Apply all Kubernetes manifests in order:

```bash
kubectl apply -f kubernetes/00-namespace.yaml
kubectl apply -f kubernetes/01-db-secret.yaml
kubectl apply -f kubernetes/02-db-pvc.yaml
kubectl apply -f kubernetes/03-db-statefulset.yaml
kubectl apply -f kubernetes/04-db-service.yaml
kubectl apply -f kubernetes/05-api-deployment.yaml
kubectl apply -f kubernetes/06-api-service.yaml
kubectl apply -f kubernetes/07-frontend-deployment.yaml
kubectl apply -f kubernetes/08-frontend-service.yaml
kubectl apply -f kubernetes/09-ingress.yaml
```

Or apply all at once:

```bash
kubectl apply -f kubernetes/
```

---

### Step 5: Verify Deployment

Check that all pods are running:

```bash
kubectl get all -n shortylink
```

You should see:
- 1 Redis pod (StatefulSet)
- 2 API pods (Deployment with 2 replicas)
- 1 Frontend pod (Deployment)
- All services (ClusterIP)
- Ingress resource

---

### Step 6: Access the Application

If using Minikube or local Kubernetes:

1. Add `shortylink.local` to your `/etc/hosts` file:
   ```bash
   echo "$(minikube ip) shortylink.local" | sudo tee -a /etc/hosts
   ```

2. Open your browser and navigate to:
   ```
   http://shortylink.local
   ```

If using a cloud Kubernetes cluster:
- Configure DNS to point `shortylink.local` to your Ingress LoadBalancer IP
- Or access via the LoadBalancer IP directly

---

## Troubleshooting

### Check Pod Status
```bash
kubectl get pods -n shortylink
```

### View Pod Logs
```bash
# API service logs
kubectl logs -l app=api-service -n shortylink -f

# Frontend service logs
kubectl logs -l app=frontend-service -n shortylink -f

# Redis logs
kubectl logs -l app=redis-db -n shortylink -f
```

### Describe Resources
```bash
kubectl describe pod <pod-name> -n shortylink
kubectl describe service api-service -n shortylink
kubectl describe ingress -n shortylink
```

### Port Forward for Testing
If Ingress is not working, you can port-forward directly:

```bash
# Frontend
kubectl port-forward -n shortylink service/frontend-service 5000:5000

# API
kubectl port-forward -n shortylink service/api-service 8000:8000
```

Then access:
- Frontend: http://localhost:5000
- API: http://localhost:8000

---

## Clean Up

To delete all resources:

```bash
kubectl delete namespace shortylink
```

This will remove all pods, services, deployments, StatefulSets, PVCs, and the namespace.
