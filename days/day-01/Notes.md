# Day 01 – Dockerizing ClaimDesk Application

**Track:** FDE Engineering | DevOps & Cloud Deployment  
**Project:** ClaimDesk – Insurance Claims Management System  
**Date:** 14 December 2026  
**Environment:** AWS EC2 – Ubuntu  
**Focus:** Docker, Containerization & Docker Hub

---

## 1. Learning Objectives

The objective of Day 01 was to understand and implement Docker-based containerization for the ClaimDesk application.

The goal was to prepare the application for a consistent, portable, and production-oriented deployment workflow on AWS EC2.

### Topics Covered

- Understanding Docker and containerization.
- Creating and configuring a Dockerfile.
- Implementing `.dockerignore`.
- Building and managing Docker images.
- Creating a custom Docker network.
- Authenticating with Docker Hub.
- Tagging Docker images.
- Understanding Docker image push and pull operations.
- Exploring container security and production practices.

---

## 2. Project Environment

| Configuration | Value |
|---|---|
| Project | ClaimDesk |
| Cloud Provider | AWS EC2 |
| Operating System | Ubuntu |
| Working Directory | `~/fde/claims-app` |
| Docker Hub Username | `chbaladharmaraju` |
| Docker Hub Repository | `chbaladharmaraju/claimdesk` |
| Image Tag | `latest` |
| Application Port | `8000` |
| Docker Network | `claim-network` |

---

## 3. Dockerfile Implementation

### What is a Dockerfile?

A Dockerfile is a text-based configuration file containing instructions required to build a Docker image.

It defines the base image, dependencies, application files, working directory, runtime configuration, and startup command.

### Multi-Stage Docker Build

The ClaimDesk Dockerfile follows a multi-stage build approach.

**Stage 1 – Builder**

- Uses Python 3.12 slim as the base image.
- Creates a Python virtual environment.
- Installs application dependencies.
- Prepares the application environment.

**Stage 2 – Runtime**

- Uses Python 3.12 slim.
- Copies the virtual environment from the builder stage.
- Creates a non-root user named `appuser`.
- Copies application files and scripts.
- Exposes application port `8000`.
- Configures a container health check.
- Starts the application using Uvicorn.

### Why Multi-Stage Builds?

Multi-stage builds separate dependency installation and application execution.

Benefits:

- Reduces unnecessary build components in the runtime image.
- Keeps the final image cleaner.
- Improves separation between build-time and runtime dependencies.
- Supports better production image management.

### Production Practices

| Practice | Purpose |
|---|---|
| Python slim image | Reduce base image size |
| Multi-stage build | Separate build and runtime environments |
| Virtual environment | Isolate Python dependencies |
| Non-root user | Reduce security risks |
| Health check | Monitor application health |
| Environment variables | Configure runtime behavior |
| Uvicorn | Run the Python ASGI application |

**Implementation note:** The Dockerfile design was reconstructed from the discussed implementation. The actual EC2 Dockerfile should be reviewed to confirm every instruction.

---

## 4. Docker Ignore Configuration

### What is `.dockerignore`?

The `.dockerignore` file specifies which files and directories Docker should exclude from the build context.

It helps:

- Reduce Docker build context size.
- Improve build efficiency.
- Prevent unnecessary files from being copied.
- Reduce the risk of exposing sensitive configuration files.

### Configuration

```dockerignore
.git
tests/
k8s/
__pycache__/
*.pyc
.env
.env.*
Dockerfile.original
```

### Explanation

| Entry | Purpose |
|---|---|
| `.git` | Excludes Git history and metadata |
| `tests/` | Excludes test files from the production build context |
| `k8s/` | Excludes Kubernetes configuration files at this stage |
| `__pycache__/` | Excludes Python cache directories |
| `*.pyc` | Excludes compiled Python files |
| `.env` | Excludes environment files |
| `.env.*` | Excludes environment-specific configuration files |
| `Dockerfile.original` | Excludes the original backup Dockerfile |

**Security best practice:** Never hardcode passwords, API keys, database credentials, or access tokens inside Dockerfiles or Docker images.

---

## 5. Hands-on Docker Implementation

### Step 1 – Navigate to the Project

```bash
cd ~/fde/claims-app
```

Verify the current directory:

```bash
pwd
```

List project files:

```bash
ls -la
```

### Step 2 – Verify Docker Installation

Check the installed Docker version:

```bash
docker --version
```

Inspect the Docker environment:

```bash
docker info
```

**Learning:** `docker --version` displays the installed Docker version, whereas `docker info` provides details about the Docker daemon, storage driver, containers, images, and other configuration.

### Step 3 – Build the Docker Image

Build the application image:

```bash
docker build -t claimdesk:latest .
```

**Command breakdown:**

| Component | Description |
|---|---|
| `docker build` | Builds a Docker image |
| `-t` | Assigns an image name and tag |
| `claimdesk` | Image name |
| `latest` | Image tag |
| `.` | Current directory as build context |

Verify available images:

```bash
docker images
```

Images observed during the task:

```text
claim:latest
claimdesk:day1
claims-app:latest
```

The selected local image for the Docker Hub workflow was:

```text
claims-app:latest
```

**Note:** Image names are case-sensitive in practice and must match the actual local image reference when running subsequent commands.

### Step 4 – Create a Docker Network

Create a custom Docker network:

```bash
docker network create claim-network
```

Verify available networks:

```bash
docker network ls
```

Inspect the network:

```bash
docker network inspect claim-network
```

### Why Do We Need Docker Networks?

A user-defined Docker bridge network allows containers to communicate with one another using their container names.

Example architecture:

```text
       ClaimDesk Application
                |
                |
         claim-network
                |
                |
         PostgreSQL DB
```

This network will be useful when integrating the ClaimDesk application with PostgreSQL.

### Step 5 – Authenticate with Docker Hub

Docker Hub username:

```text
chbaladharmaraju
```

Authenticate:

```bash
docker login -u chbaladharmaraju
```

Use a Docker Hub Personal Access Token when prompted.

Expected response:

```text
Login Succeeded
```

**Security best practice:** Use a Personal Access Token instead of exposing your Docker Hub password. Never commit credentials or tokens to GitHub.

### Step 6 – Tag the Docker Image

Docker Hub image naming convention:

```text
USERNAME/REPOSITORY:TAG
```

Tag the selected local image:

```bash
docker tag claims-app:latest chbaladharmaraju/claimdesk:latest
```

Verify the image:

```bash
docker images
```

Expected image reference:

```text
chbaladharmaraju/claimdesk:latest
```

**Learning:** Docker tagging assigns a repository name and tag to an existing image. It does not rebuild the image.

### Step 7 – Push the Image to Docker Hub

Publish the image:

```bash
docker push chbaladharmaraju/claimdesk:latest
```

This uploads the image layers to the configured Docker Hub repository.

Docker Hub repository:

https://hub.docker.com/r/chbaladharmaraju/claimdesk

**Status:** Push operation documented. Successful upload requires verification.

### Step 8 – Pull the Image from Docker Hub

Download the published image:

```bash
docker pull chbaladharmaraju/claimdesk:latest
```

This retrieves the image from Docker Hub to the local Docker environment.

**Status:** Pending verification.

---

## 6. Important Docker Commands

| Command | Purpose |
|---|---|
| `docker --version` | Check Docker version |
| `docker info` | Inspect Docker environment |
| `docker build` | Build an image |
| `docker images` | List Docker images |
| `docker ps` | List running containers |
| `docker ps -a` | List all containers |
| `docker run` | Create and start a container |
| `docker stop` | Stop a running container |
| `docker rm` | Remove a container |
| `docker rmi` | Remove an image |
| `docker network create` | Create a Docker network |
| `docker network ls` | List Docker networks |
| `docker network inspect` | Inspect network configuration |
| `docker login` | Authenticate with Docker Hub |
| `docker tag` | Assign an image tag |
| `docker push` | Publish an image |
| `docker pull` | Download an image |

---

## 7. Issues Faced and Troubleshooting

### Issue 1 – Gedit Cannot Open Display

**Error:**

```text
Gtk-WARNING: cannot open display
```

**Reason:**

The AWS EC2 instance was accessed through SSH without a graphical desktop environment.

**Solution:**

Used Nano, a terminal-based text editor.

```bash
nano Dockerfile
```

Save changes: `Ctrl + O`, then Enter.

Exit: `Ctrl + X`.

**Learning:** Remote Linux servers are commonly managed through terminal-based tools rather than graphical editors.

### Issue 2 – Docker Hub Authentication

Docker Hub authentication requires valid credentials and appropriate access permissions.

**Solution:**

```bash
docker login -u chbaladharmaraju
```

Use a valid Personal Access Token with the required permissions.

### Issue 3 – Docker Image Not Found

**Reason:**

The requested image name or tag may not exist locally.

**Troubleshooting:**

```bash
docker images
```

Rebuild the image if necessary:

```bash
docker build -t claimdesk:latest .
```

### Issue 4 – Docker Push Permission Denied

Possible reasons:

- Incorrect Docker Hub username.
- Incorrect repository name.
- Invalid Personal Access Token.
- Insufficient repository permissions.
- Incorrect image tag.

**Troubleshooting:**

Verify the Docker Hub login, image name, repository, and access permissions before retrying the push.

---

## 8. Key Concepts Learned

| Concept | Understanding |
|---|---|
| Docker | Platform for building and running containers |
| Dockerfile | Instructions used to build an image |
| Docker Image | Packaged application and dependencies |
| Docker Container | Running instance of an image |
| Docker Network | Enables communication between containers |
| Multi-Stage Build | Separates build and runtime stages |
| Docker Hub | Registry for storing and sharing images |
| Image Tag | Identifies an image version |
| Health Check | Monitors application health |
| Non-root User | Runs applications with reduced privileges |
| Docker Build Context | Files made available to the Docker build process |

---

## 9. Assessment and Viva Preparation

**Q1. What is Docker?**

Docker is a containerization platform that packages applications and their dependencies into portable containers.

**Q2. What is the difference between a Docker image and a container?**

A Docker image is a packaged template containing application code and dependencies. A container is an instance created from that image.

**Q3. Why do we use a Dockerfile?**

A Dockerfile automates Docker image creation through predefined instructions.

**Q4. What is a multi-stage Docker build?**

It uses multiple stages to separate build-time dependencies from the final runtime environment.

**Q5. Why should containers not run as root?**

Running containers as non-root reduces potential security risks and limits privileges if an application is compromised.

**Q6. What is Docker Hub?**

Docker Hub is a container registry used to store, publish, and distribute Docker images.

**Q7. What is the purpose of `.dockerignore`?**

It excludes unnecessary files from the Docker build context.

**Q8. Why do we create Docker networks?**

Docker networks enable communication between containers.

**Q9. What is the purpose of `EXPOSE 8000`?**

It documents the port the application listens on inside the container. It does not independently publish the port to the host.

**Q10. What is the purpose of a Docker health check?**

It allows Docker to periodically check the health of a container using a configured command.

---

## 10. Day 01 Progress Tracker

### Completed

- [x] Connected to AWS EC2 Ubuntu.
- [x] Navigated to the ClaimDesk project.
- [x] Worked on the Dockerfile.
- [x] Configured `.dockerignore`.
- [x] Built Docker images.
- [x] Inspected available Docker images.
- [x] Created `claim-network`.
- [x] Authenticated with Docker Hub.
- [x] Tagged an image for Docker Hub.

### Pending Verification

- [ ] Confirm successful Docker Hub image push.
- [ ] Verify repository and image tag.
- [ ] Pull the image from Docker Hub.
- [ ] Run the container.
- [ ] Verify application health.
- [ ] Test application accessibility.

---

## 11. Next Day – Kubernetes

The next learning stage is to move from standalone Docker container deployment to Kubernetes orchestration.

### Planned Topics

1. Kubernetes architecture.
2. Control Plane and Worker Nodes.
3. Pods and ReplicaSets.
4. Deployments.
5. Kubernetes Services.
6. PostgreSQL integration.
7. Pod failure and recovery testing.
8. Scaling ClaimDesk application instances.

---

## 12. Final Learning Outcome

Day 01 focused on understanding and implementing the fundamentals of Docker-based application containerization.

The major learning outcome was understanding the Docker image lifecycle and how application images can be prepared for distribution through Docker Hub.

### Docker Image Lifecycle

```text
       Application Source
                |
                v
            Dockerfile
                |
                v
           Docker Build
                |
                v
            Docker Image
                |
                v
             Docker Tag
                |
                v
             Docker Hub
                |
                v
             Docker Pull
                |
                v
         Container Deployment
```

**Day 01 Focus:** Docker fundamentals, application containerization, image management, Docker networking, and Docker Hub.

**Next Focus:** Kubernetes architecture, orchestration, deployment, and scaling of the ClaimDesk application.

---

**Learning Track:** FDE Engineering | DevOps & Cloud Deployment  
**Project:** ClaimDesk – Insurance Claims Management System  
**Day:** 01 – Dockerization