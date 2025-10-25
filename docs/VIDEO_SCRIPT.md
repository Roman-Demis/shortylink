# ShortyLink - 5-Minute Video Presentation Script

## Overview
This script guides you through a 5-minute video presentation demonstrating the ShortyLink URL shortener application.

---

## **Minute 0-1: Introduction to ShortyLink**

### Visual: Title slide or code editor showing project structure

**Script**:

> "Hello everyone! Today I'm presenting **ShortyLink**, a microservice-based URL shortener application that I built for my cloud computing assignment.
>
> ShortyLink allows users to convert long, unwieldy URLs into short, shareable links. For example, a 200-character Amazon product URL can be shortened to something like 'shortylink.local/abc1234'. When someone clicks that short link, they're automatically redirected to the original URL, and we track how many times each link has been clicked.
>
> What makes this project special is not just what it does, but *how* it's built. ShortyLink demonstrates modern cloud-native architecture using Docker containers, Kubernetes orchestration, and microservice design patterns. It's scalable, resilient, and ready for production deployment in the cloud.
>
> Let me walk you through the architecture."

---

## **Minute 1-2: Architecture Walkthrough**

### Visual: Architecture diagram (draw on whiteboard or show diagram)

**Script**:

> "ShortyLink follows a **3-tier microservice architecture**. Let me explain each component:
>
> **First, the Frontend Service.** This is a Python Flask application that serves a simple web interface. Users enter their long URL into a form, and JavaScript uses the `fetch()` API to send a POST request to our backend API. The frontend is stateless and containerized, so we can scale it horizontally by adding more replicas.
>
> **Second, the API Service.** This is the brain of the application, built with FastAPI for high performance. It exposes two main endpoints:
> - `POST /api/links` accepts a long URL, generates a unique 7-character short code using the `shortuuid` library, stores the mapping in Redis, and returns the shortened URL to the user.
> - `GET /{short_code}` looks up the short code in Redis, atomically increments a click counter, and redirects the user to the original URL with an HTTP 302 response.
>
> The API service is configured to run 2 replicas for high availability, and it connects to Redis using environment variables for configuration.
>
> **Third, the Database Service.** We're using Redis, an in-memory data store, perfect for fast lookups. Redis is deployed as a Kubernetes StatefulSet with persistent storage, so our data survives pod restarts. We store two types of data: the URL mappings (short code to long URL) and click counters for analytics.
>
> **Communication between services** happens through Kubernetes ClusterIP Services, which provide stable DNS names. The API service finds Redis using the hostname 'redis-db', and an Ingress controller routes external traffic to the frontend and API.
>
> Now let's see it in action."

---

## **Minute 2-3: Live Demo**

### Visual: Terminal and browser side-by-side

**Script**:

> "Let me show you the application running in Kubernetes. First, I'll check the status of all our resources:
>
> ```bash
> kubectl get all -n shortylink
> ```
>
> [Wait for command output]
>
> As you can see, we have:
> - Our Redis StatefulSet with 1 pod running
> - The API deployment with 2 pods for redundancy
> - The frontend deployment with 1 pod
> - And all the associated services
>
> Everything is healthy and ready. Now let's open the application in a browser.
>
> [Open browser to http://shortylink.local]
>
> Here's the ShortyLink interface. Let me shorten a URL. I'll enter a long URL here...
>
> [Type: https://www.example.com/very/long/path/to/some/resource/that/we/want/to/shorten]
>
> ...and click 'Shorten URL'.
>
> [Click button, wait for response]
>
> Perfect! The API generated this short link: `http://shortylink.local/Xy9KmPq`. Let me copy this and test the redirect.
>
> [Click 'Visit Link' or open new tab with short URL]
>
> Excellent! It redirected me to the original URL, and the click counter was incremented in Redis. This demonstrates the full flow: frontend to API to database and back.
>
> Now let's see what's happening behind the scenes."

---

## **Minute 3-4: Showing Logs**

### Visual: Terminal showing kubectl logs

**Script**:

> "To see the API in action, I'll tail the logs from the API service pods:
>
> ```bash
> kubectl logs -l app=api-service -n shortylink -f
> ```
>
> [Wait for logs to appear]
>
> You can see the log entries streaming from both API replicas. Let me create another short link...
>
> [Switch to browser, create another short link]
>
> [Switch back to logs]
>
> There it is! You can see the POST request to `/api/links`, showing:
> - The incoming request with the long URL
> - The generated short code
> - The Redis operation storing the mapping
> - The HTTP 200 response returning the short URL
>
> Now let me click that short link to trigger a redirect...
>
> [Click short link in browser]
>
> [Point to logs]
>
> And here's the GET request to `/{short_code}`, showing:
> - The Redis lookup for the long URL
> - The atomic increment of the click counter
> - The HTTP 302 redirect response
>
> This demonstrates the microservice communication—the API service talking to Redis, all orchestrated by Kubernetes. The logs also show that requests are being load-balanced across the two API replicas, which you can tell from the different pod names in the logs.
>
> Now let me show you how this is configured in Kubernetes."

---

## **Minute 4-5: Code/YAML Walkthrough**

### Visual: Code editor showing YAML files

**Script**:

> "Let me walk you through the key Kubernetes configuration that makes this possible.
>
> First, the **API deployment** in `05-api-deployment.yaml`:
>
> [Show file, scroll to relevant sections]
>
> Notice a few things:
> - `replicas: 2` — This gives us horizontal scalability and high availability. If I wanted to handle more traffic, I could simply change this to 5 or 10.
> - The `image` references my Docker Hub repository. I built this image from the FastAPI code and pushed it to the registry.
> - The `env` section injects environment variables. `REDIS_HOST` is set to 'redis-db', the Kubernetes service name. `REDIS_PASSWORD` comes from a Secret, which I'll show in a moment.
> - We have `livenessProbe` and `readinessProbe` checking the `/health` endpoint, so Kubernetes automatically restarts unhealthy pods and removes them from the load balancer.
>
> Next, the **Redis StatefulSet** in `03-db-statefulset.yaml`:
>
> [Show file, scroll to relevant sections]
>
> This is where data persistence happens:
> - It's a StatefulSet, not a Deployment, because we need stable pod identity and persistent storage.
> - The `volumeMounts` section mounts our PersistentVolumeClaim at `/data`. This is where Redis stores its data.
> - The PVC is defined in `02-db-pvc.yaml` and requests 1 gigabyte of storage. Even if this pod crashes or is rescheduled, the data persists on that volume.
> - The `command` section configures Redis with authentication (`--requirepass`) using the password from our Secret, and enables append-only file mode for durability.
>
> Finally, here's the **Secret** in `01-db-secret.yaml`:
>
> [Show file]
>
> The `redis-password` is base64-encoded. This demonstrates secure credential management—we're not hardcoding passwords in our application code. Kubernetes injects this as an environment variable into both the Redis pod and the API pods.
>
> [Optional: Show Ingress briefly]
>
> And the **Ingress** routes traffic: root path to frontend, `/api/*` to the API, and all other paths to the API for redirects.
>
> **In summary**, ShortyLink demonstrates:
> - **Microservice architecture** with clear separation of concerns
> - **Horizontal scalability** through stateless services and Kubernetes Deployments
> - **Data persistence** using StatefulSets and PersistentVolumeClaims
> - **Security** through Kubernetes Secrets for credential management
> - **Resilience** through health checks, multiple replicas, and self-healing infrastructure
>
> This architecture is cloud-ready and could easily be deployed to AWS EKS, Google GKE, or Azure AKS.
>
> Thank you for watching! I'm happy to answer any questions."

---

## Tips for Recording

1. **Rehearse the script** multiple times to stay within the 5-minute limit
2. **Have the application already deployed** before recording to avoid waiting for pods to start
3. **Test all commands** beforehand to ensure they work smoothly
4. **Use screen recording software** like OBS Studio, Zoom, or QuickTime
5. **Speak clearly and at a moderate pace** — not too fast, not too slow
6. **Point with your cursor** to highlight important parts of logs, YAML, or browser
7. **Have a backup plan**: If live demo fails, have screenshots or pre-recorded clips ready
8. **End with confidence**: Summarize key points and thank your audience

---

## Visual Aids to Prepare

1. **Architecture Diagram**: Draw or create a diagram showing:
   - Frontend Service
   - API Service
   - Redis Database
   - Ingress routing
   - Kubernetes Services connecting them

2. **Browser Tabs**: Pre-open:
   - ShortyLink application
   - A long URL to shorten (e.g., from Amazon, Wikipedia, or a documentation page)

3. **Terminal Windows**: Pre-configure with:
   - Window 1: `kubectl get all -n shortylink`
   - Window 2: `kubectl logs -l app=api-service -n shortylink -f`

4. **Code Editor**: Open files in this order:
   - `kubernetes/05-api-deployment.yaml`
   - `kubernetes/03-db-statefulset.yaml`
   - `kubernetes/01-db-secret.yaml`
   - `kubernetes/09-ingress.yaml`

Good luck with your presentation!
