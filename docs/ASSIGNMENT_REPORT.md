# ShortyLink - Microservice URL Shortener
## University Assignment Report
# ShortyLink Microservices Application

**Student Name:** Roman Demissie Bekur  
**Course:** PA2577 – Cloud Computing och Big Data  
**Institution:** Blekinge Institute of Technology (BTH), Sweden  
**Date:** October 2025

---

## 1. Application Description

**ShortyLink** is a cloud-native URL shortener application designed as a microservice-based system. The application allows users to convert long URLs into short, easy-to-share links. When users access a shortened link, they are automatically redirected to the original URL, and the application tracks click analytics for each link. ShortyLink demonstrates modern software engineering practices by implementing a 3-tier architecture with separate frontend, backend API, and database services. The application is containerized using Docker and orchestrated using Kubernetes, making it highly scalable, resilient, and suitable for cloud deployment.

---

## 2. Software Architecture Design

### Overview

ShortyLink follows a **3-tier microservice architecture** pattern, separating concerns into distinct, independently deployable services:

1. **Frontend Service** (Presentation Tier)
2. **API Service** (Application/Business Logic Tier)
3. **Link Database Service** (Data Tier)

### Component Responsibilities

#### Frontend Service (`frontend-service`)

**Technology**: Python Flask

**Responsibilities**:
- Serves a single-page web application to users
- Provides an intuitive user interface for URL shortening
- Implements client-side JavaScript using `fetch()` API to communicate with the backend
- Handles user input validation and displays shortened URLs

**Architecture Principles**:
- **Stateless**: The frontend does not maintain session state; all data is managed by the API
- **Horizontally Scalable**: Multiple frontend replicas can run simultaneously (configured with 1 replica, can be increased)
- **Containerized**: Runs in a Docker container based on `python:3.10-slim`

#### API Service (`api-service`)

**Technology**: Python FastAPI

**Responsibilities**:
- Provides RESTful API endpoints for URL shortening and redirection
- **POST /api/links**: Accepts a long URL, generates a unique 7-character short code using `shortuuid`, stores the mapping in Redis, and returns the shortened URL
- **GET /{short_code}**: Retrieves the original URL from Redis, atomically increments a click counter using Redis `INCR`, and returns an HTTP 302 redirect response
- **GET /stats/{short_code}**: (Additional endpoint) Returns click statistics for a given short code
- Manages all business logic and data validation
- Connects to Redis database using environment variables for configuration

**Architecture Principles**:
- **Stateless**: No session data is stored in the API; all state is persisted in Redis
- **Horizontally Scalable**: Configured with 2 replicas for high availability and load distribution
- **Service Discovery**: Discovers the Redis database using Kubernetes DNS (`redis-db` service name)
- **Configuration via Environment**: Uses `REDIS_HOST` and `REDIS_PASSWORD` environment variables injected from Kubernetes Secrets

#### Link Database Service (`link-db-service`)

**Technology**: Redis 7 (Alpine)

**Responsibilities**:
- Stores URL mappings: `url:{short_code}` → `long_url`
- Maintains click counters: `clicks:{short_code}` → `click_count`
- Provides atomic operations for thread-safe click counting
- Ensures data persistence using append-only file (AOF)

**Architecture Principles**:
- **Stateful**: Redis maintains persistent state using a StatefulSet
- **Data Persistence**: Uses a PersistentVolumeClaim (PVC) to store data on persistent storage, ensuring data survives pod restarts
- **Secured**: Password-protected using Kubernetes Secrets
- **Single Instance**: Currently configured with 1 replica (can be migrated to Redis Cluster for horizontal scaling)

### Kubernetes Deployment Architecture

#### Service Discovery

All services communicate using **Kubernetes ClusterIP Services**:
- `frontend-service`: Exposes the Flask frontend on port 5000
- `api-service`: Exposes the FastAPI backend on port 8000
- `redis-db`: Exposes Redis on port 6379

Services discover each other using Kubernetes DNS. For example, the API service connects to Redis using the hostname `redis-db`, which Kubernetes resolves to the Redis pod IP address.

#### Ingress Routing

The **Ingress Controller** routes external traffic to the appropriate services:

| Path Pattern | Target Service | Purpose |
|-------------|---------------|---------|
| `/` | `frontend-service:5000` | Serves the web UI |
| `/api/*` | `api-service:8000` | Handles API requests for URL shortening |
| `/{short_code}` | `api-service:8000` | Handles redirects for shortened URLs |

This routing strategy allows:
- Users to access the frontend at the root path
- Frontend JavaScript to call `/api/links` for shortening operations
- Short URLs (e.g., `http://shortylink.local/abc1234`) to redirect directly through the API service

#### Secret Management

Database credentials are managed using **Kubernetes Secrets**:
- `redis-secret`: Stores the base64-encoded Redis password
- Environment variables inject the secret into the Redis StatefulSet and API Deployment
- This prevents hardcoding sensitive credentials in application code or configuration files

#### Persistent Storage

The Redis database uses:
- **PersistentVolumeClaim (PVC)**: Requests 1Gi of storage from the cluster
- **StatefulSet**: Ensures the same volume is mounted across pod restarts
- **Volume Mount**: Mounts the PVC at `/data` in the Redis container for AOF persistence

---

## 3. Benefits and Challenges Discussion

### Benefits of the Microservice Architecture

#### 1. Independent Horizontal Scalability

Each service can scale independently based on demand:
- **API Service**: Configured with 2 replicas to handle increased API traffic. Can scale to 10+ replicas during peak loads.
- **Frontend Service**: Can scale to multiple replicas to serve more concurrent users.
- **Database**: While currently single-instance, can be migrated to Redis Cluster for horizontal scaling.

This independence allows efficient resource utilization—scaling only the components under load rather than the entire application.

#### 2. Resilience and Fault Isolation

Service isolation provides fault tolerance:
- If the frontend crashes, the API continues to process direct redirect requests
- If one API pod fails, the remaining pod(s) continue serving requests (self-healing via Kubernetes)
- Database failures are isolated and don't crash the entire application

Kubernetes **health checks** (liveness and readiness probes) automatically detect and restart failed pods, ensuring high availability.

#### 3. Technology Flexibility

Each service can use the most appropriate technology:
- Flask for simple frontend rendering
- FastAPI for high-performance asynchronous API handling
- Redis for fast in-memory data access

Services can be upgraded or rewritten independently without affecting others, as long as the API contract is maintained.

#### 4. Independent Deployment

Each microservice is containerized and deployed separately:
- Developers can update the frontend without redeploying the API or database
- CI/CD pipelines can deploy services independently, enabling faster release cycles
- Rollbacks can target individual services rather than the entire application

---

### Challenges and Mitigation Strategies

#### Challenge 1: Security

**Issue**: Microservices introduce multiple network communication points, increasing the attack surface. Database credentials must be protected, and inter-service communication must be secured.

**Mitigations**:

1. **Kubernetes Secrets for Credential Management**:
   - Database passwords are stored in `redis-secret` as base64-encoded values
   - Secrets are injected as environment variables, not hardcoded in code
   - **Future Enhancement**: Use external secret management tools (e.g., HashiCorp Vault, AWS Secrets Manager) for rotation and auditing

2. **Network Policies**:
   - Kubernetes NetworkPolicies can restrict traffic between pods
   - Example: Only allow `api-service` to connect to `redis-db` on port 6379
   - Deny all traffic by default, then whitelist specific service-to-service communication
   - **Future Enhancement**: Implement mTLS (mutual TLS) using service mesh (e.g., Istio, Linkerd) for encrypted inter-service communication

3. **RBAC (Role-Based Access Control)**:
   - Kubernetes RBAC restricts which users and service accounts can access resources
   - Limit permissions to the minimum required for each service

#### Challenge 2: Database Bottleneck

**Issue**: The API service can scale to many replicas, but the single Redis instance may become a bottleneck under high load. All API replicas share the same Redis database, which has finite CPU, memory, and I/O capacity.

**Symptoms**:
- Increased API latency as the database becomes saturated
- Redis CPU/memory reaching resource limits
- Connection pool exhaustion

**Mitigations**:

1. **Vertical Scaling** (Short-term):
   - Increase Redis resource limits (CPU and memory) in the StatefulSet
   - Allocate larger storage for the PersistentVolumeClaim

2. **Read Replicas** (Medium-term):
   - Deploy Redis in master-replica configuration
   - Direct read operations (e.g., `GET url:{short_code}`) to replicas
   - Write operations (e.g., `SET`, `INCR`) go to the master

3. **Redis Cluster** (Long-term):
   - Migrate to Redis Cluster for horizontal scaling
   - Data is sharded across multiple Redis nodes
   - Provides both high availability and increased throughput
   - Requires application code changes to handle cluster-aware clients

4. **Caching Layer**:
   - Add an in-memory cache in the API service for frequently accessed URLs
   - Reduce database read load by caching popular short codes

#### Challenge 3: Data Persistence and Availability

**Issue**: If the Redis pod crashes or is rescheduled, data could be lost unless properly persisted. Additionally, a single Redis instance creates a single point of failure.

**Mitigations**:

1. **StatefulSet for Stable Identity**:
   - Redis is deployed as a StatefulSet, ensuring the same pod identity and volume across restarts
   - Unlike Deployments, StatefulSets guarantee stable network identity and persistent storage

2. **PersistentVolumeClaim (PVC)**:
   - The Redis data directory (`/data`) is mounted from a PVC
   - Data persists even if the pod is deleted or rescheduled
   - The PVC is backed by the cluster's storage class (e.g., cloud provider disk, NFS, local storage)

3. **Redis Append-Only File (AOF)**:
   - Redis is configured with `--appendonly yes`
   - Every write operation is logged to disk before being acknowledged
   - On restart, Redis replays the AOF to rebuild the in-memory dataset
   - Provides durability at the cost of slight write performance overhead

4. **Backup Strategy** (Future Enhancement):
   - Schedule regular snapshots (RDB files) to external storage (e.g., S3, Google Cloud Storage)
   - Implement automated restore procedures for disaster recovery

5. **High Availability** (Future Enhancement):
   - Deploy Redis with Sentinel for automatic failover
   - Or migrate to Redis Cluster with multiple master nodes
   - Ensures the database remains available even if one node fails

#### Challenge 4: Inter-Service Communication Complexity

**Issue**: Microservices require network calls between components, introducing latency, failure modes, and complexity.

**Mitigations**:

1. **Service Mesh** (Advanced):
   - Use Istio or Linkerd for observability, retries, circuit breakers, and mTLS

2. **Health Checks and Probes**:
   - Liveness and readiness probes ensure only healthy pods receive traffic
   - Kubernetes automatically removes unhealthy pods from service endpoints

3. **Retry and Timeout Logic**:
   - API service implements connection timeouts for Redis
   - Retry logic for transient network failures

#### Challenge 5: Monitoring and Debugging

**Issue**: Distributed systems are harder to debug than monoliths. Errors may span multiple services, and logs are scattered across pods.

**Mitigations**:

1. **Centralized Logging**:
   - Use the EFK stack (Elasticsearch, Fluentd, Kibana) or Loki for log aggregation
   - Query logs from all services in a single interface

2. **Distributed Tracing**:
   - Implement OpenTelemetry or Jaeger to trace requests across services
   - Identify bottlenecks and failures in multi-service request flows

3. **Metrics and Alerting**:
   - Use Prometheus to scrape metrics from all services
   - Grafana dashboards visualize API latency, error rates, and Redis performance
   - Alertmanager sends notifications for anomalies

---

## Conclusion

ShortyLink demonstrates the power and complexity of microservice architectures. By separating concerns into frontend, API, and database tiers, the application achieves independent scalability, resilience, and flexibility. However, this architecture introduces challenges in security, database bottlenecks, data persistence, and operational complexity. The proposed mitigation strategies—Kubernetes Secrets, NetworkPolicies, Redis Cluster, StatefulSets with PVCs, and observability tools—address these challenges and provide a roadmap for production-ready deployment.

This project showcases key cloud-native principles:
- **Containerization**: Docker for consistent deployment across environments
- **Orchestration**: Kubernetes for automated scaling, self-healing, and service discovery
- **Stateless Services**: Frontend and API for horizontal scalability
- **Persistent Storage**: StatefulSets and PVCs for database durability
- **Infrastructure as Code**: Declarative YAML manifests for reproducible deployments

ShortyLink is not just a URL shortener—it's a blueprint for building modern, cloud-native applications.
