# 🔗 ShortyLink - Microservice URL Shortener

A cloud-native URL shortener built with microservice architecture, containerized with Docker, and orchestrated with Kubernetes.

## 📋 Overview

ShortyLink is a scalable URL shortening service that demonstrates modern cloud-native application development. It converts long URLs into short, shareable links and tracks click analytics.

### Key Features

- **URL Shortening**: Generate unique 7-character short codes
- **Automatic Redirects**: HTTP 302 redirects to original URLs
- **Click Tracking**: Atomic click counters for analytics
- **Microservice Architecture**: Independently scalable services
- **Cloud-Native**: Kubernetes-ready for production deployment
- **Persistent Storage**: Data survives pod restarts and failures

## 🏗️ Architecture

ShortyLink follows a **3-tier microservice architecture**:

### Components

1. **Frontend Service** (Flask)
   - Serves web UI with JavaScript fetch() API integration
   - Stateless and horizontally scalable
   - Port: 5000

2. **API Service** (FastAPI)
   - RESTful API for URL shortening and redirection
   - 2 replicas for high availability
   - Endpoints:
     - `POST /api/links` - Create short URL
     - `GET /{short_code}` - Redirect to long URL
     - `GET /stats/{short_code}` - Get click statistics
   - Port: 8000

3. **Database Service** (Redis)
   - In-memory data store with persistence
   - StatefulSet with PersistentVolumeClaim
   - Password-protected with Kubernetes Secrets
   - Port: 6379

## 📁 Project Structure

```
shortylink/
├── frontend/
│   ├── app.py              # Flask application
│   ├── templates/
│   │   └── index.html      # Web UI with JavaScript
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile          # Container image definition
├── api/
│   ├── app.py              # FastAPI application
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile          # Container image definition
├── kubernetes/
│   ├── 00-namespace.yaml           # Namespace definition
│   ├── 01-db-secret.yaml           # Redis credentials
│   ├── 02-db-pvc.yaml              # Persistent storage claim
│   ├── 03-db-statefulset.yaml      # Redis StatefulSet
│   ├── 04-db-service.yaml          # Redis service
│   ├── 05-api-deployment.yaml      # API deployment
│   ├── 06-api-service.yaml         # API service
│   ├── 07-frontend-deployment.yaml # Frontend deployment
│   ├── 08-frontend-service.yaml    # Frontend service
│   └── 09-ingress.yaml             # Ingress routing
└── docs/
    ├── ASSIGNMENT_REPORT.md        # Full technical report
    ├── DEPLOYMENT_INSTRUCTIONS.md  # Docker & K8s deployment guide
    └── VIDEO_SCRIPT.md             # 5-minute presentation script
```

## 🚀 Quick Start

### Prerequisites

- Docker installed and running
- Kubernetes cluster (Minikube, Kind, or cloud provider)
- kubectl configured
- Docker Hub account

### 1. Build and Push Docker Images

```bash
# Build and push frontend
cd frontend
docker build -t YOUR_DOCKERHUB_USERNAME/shorty-frontend:v1 .
docker push YOUR_DOCKERHUB_USERNAME/shorty-frontend:v1

# Build and push API
cd ../api
docker build -t YOUR_DOCKERHUB_USERNAME/shorty-api:v1 .
docker push YOUR_DOCKERHUB_USERNAME/shorty-api:v1
```

### 2. Update Kubernetes Manifests

Edit `kubernetes/05-api-deployment.yaml` and `kubernetes/07-frontend-deployment.yaml`:
- Replace `YOUR_DOCKERHUB_USERNAME` with your Docker Hub username

### 3. Deploy to Kubernetes

```bash
# Apply all manifests
kubectl apply -f kubernetes/

# Verify deployment
kubectl get all -n shortylink
```

### 4. Access the Application

#### Local Kubernetes (Minikube/Kind)

```bash
# Add to /etc/hosts
echo "$(minikube ip) shortylink.local" | sudo tee -a /etc/hosts

# Open browser
open http://shortylink.local
```

#### Port Forwarding (Alternative)

```bash
# Frontend
kubectl port-forward -n shortylink service/frontend-service 5000:5000

# Access at http://localhost:5000
```

## 🛠️ Development

### Local Testing (Without Kubernetes)

#### Run Redis

```bash
docker run -d -p 6379:6379 --name redis redis:7-alpine --requirepass supersecret
```

#### Run API Service

```bash
cd api
pip install -r requirements.txt
export REDIS_HOST=localhost
export REDIS_PASSWORD=supersecret
uvicorn app:app --host 0.0.0.0 --port 8000
```

#### Run Frontend Service

```bash
cd frontend
pip install -r requirements.txt
python app.py
```

Access:
- Frontend: http://localhost:5000
- API: http://localhost:8000

## 📊 Monitoring

### View Logs

```bash
# API logs
kubectl logs -l app=api-service -n shortylink -f

# Frontend logs
kubectl logs -l app=frontend-service -n shortylink -f

# Redis logs
kubectl logs -l app=redis-db -n shortylink -f
```

### Check Health

```bash
# All resources
kubectl get all -n shortylink

# Describe pod
kubectl describe pod <pod-name> -n shortylink
```

## 🔒 Security

- **Secrets Management**: Redis password stored in Kubernetes Secret
- **Base64 Encoding**: Password encoded in `01-db-secret.yaml`
- **Environment Variables**: Credentials injected via environment
- **No Hardcoded Secrets**: All sensitive data externalized

### Future Enhancements

- Network Policies for pod-to-pod communication restrictions
- mTLS using service mesh (Istio/Linkerd)
- External secret management (Vault, AWS Secrets Manager)

## 📈 Scalability

### Horizontal Scaling

```bash
# Scale API service
kubectl scale deployment api-service -n shortylink --replicas=5

# Scale frontend
kubectl scale deployment frontend-service -n shortylink --replicas=3
```

### Database Scaling

Current: Single Redis instance
Future:
- Redis master-replica for read scaling
- Redis Cluster for horizontal data sharding

## 🧪 Testing

### Test URL Shortening

```bash
curl -X POST http://localhost:8000/api/links \
  -H "Content-Type: application/json" \
  -d '{"long_url": "https://www.example.com/very/long/url"}'
```

### Test Redirect

```bash
curl -I http://localhost:8000/abc1234
```

### Test Stats

```bash
curl http://localhost:8000/stats/abc1234
```

## 📚 Documentation

- **[Assignment Report](docs/ASSIGNMENT_REPORT.md)**: Detailed architecture, benefits, and challenges
- **[Deployment Instructions](docs/DEPLOYMENT_INSTRUCTIONS.md)**: Step-by-step deployment guide
- **[Video Script](docs/VIDEO_SCRIPT.md)**: 5-minute presentation outline

## 🗑️ Cleanup

```bash
# Delete all resources
kubectl delete namespace shortylink

# Stop local Redis
docker stop redis && docker rm redis
```

## 🎓 Learning Objectives

This project demonstrates:

1. **Microservice Architecture**: Service decomposition and separation of concerns
2. **Containerization**: Docker image creation and registry management
3. **Kubernetes Orchestration**: Deployments, StatefulSets, Services, Ingress
4. **Persistent Storage**: PVCs and StatefulSets for data durability
5. **Secret Management**: Secure credential handling
6. **Scalability**: Horizontal scaling of stateless services
7. **Service Discovery**: Kubernetes DNS and ClusterIP services
8. **Health Checks**: Liveness and readiness probes

## 🤝 Contributing

This is a university assignment project. For educational purposes only.

## 📝 License

Educational use only.

## 👤 Author

Created for Cloud Computing course assignment.

## 🙏 Acknowledgments

- Flask and FastAPI frameworks
- Redis for fast in-memory data storage
- Kubernetes for container orchestration
- Docker for containerization
