# Day 02 – ClaimDesk Kubernetes Deployment and Database Recovery

**Track:** FDE Engineering | DevOps & Cloud Deployment  
**Project:** ClaimDesk – Insurance Claims Management System  
**Date:** 15 December 2026  
**Environment:** AWS EC2 (Ubuntu) + Amazon EKS  
**Focus:** Kubernetes Deployments, Services, Pod Recovery, PostgreSQL and YAML Configuration

---

## 1. Today's Objective

The objective was to deploy and verify the ClaimDesk application and PostgreSQL database using Kubernetes.

The main focus was understanding how Kubernetes maintains application replicas, automatically recreates deleted pods, and handles temporary database storage.

## 2. Kubernetes YAML Configuration

Reviewed and formatted the following Kubernetes manifest files:

- `k8s/app.yaml`
- `k8s/postgres.yaml`

### ClaimDesk Application

- Deployment name: `claimdesk`
- Replicas: 2
- Container port: 8000
- Image: `686890424163.dkr.ecr.us-west-2.amazonaws.com/claimdesk:day1`
- Service type: ClusterIP
- Service port: 80
- Target port: 8000

Configured environment variables using Kubernetes ConfigMap and Secret references.

### PostgreSQL Database

- Deployment name: `postgres`
- Replicas: 1
- Image: `postgres:16-alpine`
- Container port: 5432
- Service name: `postgres`
- Service port: 5432

Configured database credentials using Kubernetes Secret references.

## 3. Application Health Verification

Executed:

```bash
curl http://localhost:8080/health
```

Result:

```json
{"status":"ok"}
```

Verified the claims endpoint:

```bash
curl http://localhost:8080/claims
```

Successfully retrieved four sample insurance claims.

## 4. Kubernetes Pod Recovery Test

Deleted one ClaimDesk application pod:

```bash
kubectl delete pod claimdesk-565449b54b-l8knt
```

Verified the pods:

```bash
kubectl get pods -o wide
```

### Observation

- Kubernetes detected that one application replica was missing.
- The Deployment automatically created a replacement pod.
- Both ClaimDesk replicas returned to Running status.
- PostgreSQL continued running.

**Result:** Successful automatic pod recovery.

## 5. PostgreSQL Pod Recovery and Data Loss Test

Deleted the PostgreSQL pod:

```bash
kubectl delete pod postgres-5b8785d7fd-dnncv
```

Verified the new pod:

```bash
kubectl get pods -o wide
```

Kubernetes automatically created a replacement PostgreSQL pod.

Checked the claims endpoint:

```bash
curl http://localhost:8081/claims
```

Result:

```json
[]
```

### Observation

The previous four claims disappeared after PostgreSQL pod recreation.

**Reason:** PostgreSQL was configured with `emptyDir` storage.

The `emptyDir` volume is temporary and its data is deleted when the pod is removed.

**Result:** PostgreSQL pod recovery successful; previous database records were not preserved.

## 6. Kubernetes Services

Verified Kubernetes Services:

```bash
kubectl get svc
```

Observed the following services:

| Service | Type | Port |
|---|---|---|
| claimdesk | ClusterIP | 80 |
| postgres | ClusterIP | 5432 |
| kubernetes | ClusterIP | 443 |

Understood how Kubernetes Services provide stable internal networking for application and database pods.

## 7. Important Commands Practiced

```bash
kubectl get pods -o wide
kubectl get svc
kubectl get deployments
kubectl get pvc
kubectl get pv
kubectl get storageclass

kubectl delete pod <pod-name>

kubectl port-forward svc/claimdesk 8081:80

curl http://localhost:8081/health
curl http://localhost:8081/claims
```

## 8. Key Learnings

1. Kubernetes Deployments maintain the desired number of replicas.
2. Kubernetes automatically recreates deleted pods.
3. Services provide stable networking between Kubernetes workloads.
4. ConfigMaps store application configuration.
5. Secrets provide a mechanism to inject sensitive configuration.
6. `emptyDir` provides temporary storage.
7. Deleting a pod using `emptyDir` removes its stored data.
8. Persistent Volumes (PV) and Persistent Volume Claims (PVC) are important for database data persistence.

## 9. Conclusion

Successfully deployed and verified the ClaimDesk application and PostgreSQL database on Kubernetes.

Demonstrated automatic application pod recovery and PostgreSQL pod recreation.

Also verified that temporary `emptyDir` storage does not preserve database records after pod deletion.

This exercise provided practical understanding of Kubernetes Deployments, Services, pod lifecycle management and the importance of persistent storage.

**Next Step:** Implement Persistent Volume and Persistent Volume Claim configuration to preserve PostgreSQL data across pod recreation.