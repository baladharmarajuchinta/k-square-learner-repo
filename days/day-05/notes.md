# Day 5 — ClaimDesk Managed Database, HPA and NetworkPolicy Integration (us-west-2)

**Author:** Bala Dharmaraju

**Status:** Adapted lab guide; not verified in the author’s AWS account. Replace all angle-bracket placeholders before running commands. Source results are reference expectations only.

**Task:** Set up a managed PostgreSQL-family database cluster in a new region, connect the existing ClaimDesk application to it, and implement Horizontal Pod Autoscaling and Kubernetes NetworkPolicies.

**Target outcome:** Deploy ClaimDesk from ECR on an Oregon kubeadm cluster with private Aurora PostgreSQL, HPA and NetworkPolicies. Deployment and validation are pending.

---

## 1) Delivery summary

| Area | Target / reference result |
|---|---|
| Region | `us-west-2` (Oregon), separate from the existing Ohio (`us-east-1`) estate |
| Kubernetes compute | Reused existing master/worker EC2 instances, kubeadm `v1.37.4` on both nodes |
| Managed database | `claimdesk-pg-cluster` — Amazon Aurora PostgreSQL `17.9`, Serverless v2, `0.5–4 ACU`, private, writer in `us-west-2c`, reader in `us-west-2a` |
| Endpoints | Writer `<RDS_WRITER_ENDPOINT>`, reader `<RDS_READER_ENDPOINT>`, port `5432` |
| DB networking | DB subnet group `claimdesk-db-subnets` across `us-west-2a/b/c`; SG `<SG_ID_1>` allows TCP 5432 only from node SG `<SG_ID_2>`; no public access |
| DB protection | Storage encryption `sse-rds`, automated backups with 1-day retention |
| Container image | `${AWS_ACCOUNT_ID}.dkr.ecr.us-west-2.amazonaws.com/dev/claimdesk:oregon-v1`, digest `<IMAGE_DIGEST>` |
| Kubernetes app | Namespace `claimdesk`, Deployment `claimdesk` (2 replicas), Service `claimdesk` (`80 -> 8000`), non-root `appuser` |
| Autoscaling | HPA `claimdesk-hpa`, CPU utilisation 70%, `minReplicas=2`, `maxReplicas=4`, scale-down stabilisation 300s |
| Network security | Default-deny in `claimdesk` namespace plus explicit allow rules for DNS, RDS TCP 5432 and approved ingress on TCP 8000; no unrestricted egress |
| Secrets | Runtime `DATABASE_URL` injected from Kubernetes Secret `claimdesk-db-secret` with `sslmode=require`; AWS Secrets Manager sync command included below |
| Local verification | `compileall` passed, `docker build` passed, `pytest -q` against local Postgres → **4 passed** |

---

## 2) Region and existing infrastructure

- New region: **`us-west-2` (Oregon)**. The Ohio cluster in `us-east-1` was left untouched.
- Existing EC2 instances were reused; no instance was terminated, replaced or resized.

| Role | Instance ID | Private IP | Public IP | OS / size |
|---|---|---|---|---|
| master | `<I_ID_1>` | `<MASTER_PRIVATE_IP>` | `<MASTER_PUBLIC_IP>` | Ubuntu 24.04.5 LTS, `c7i-flex.large`, 2 vCPU / 3.7 GiB |
| worker | `<I_ID_2>` | `<WORKER_PRIVATE_IP>` | `<WORKER_PUBLIC_IP>` | Ubuntu 24.04.5 LTS, `c7i-flex.large`, 2 vCPU / 3.7 GiB |

Platform verification commands:

```bash
kubeadm version -o short   # v1.37.4
kubelet --version          # v1.37.4
kubectl version --client   # v1.37.4
systemctl is-active containerd
```

- Swap disabled, IP forwarding and bridge netfilter sysctls enabled, `containerd` active.
- VPC `<VPC_ID_1>`, CIDR `<VPC_CIDR>`.
- Subnets: `<SUBNET_ID_1>` (`us-west-2a`), `<SUBNET_ID_2>` (`us-west-2b`), `<SUBNET_ID_3>` (`us-west-2c`, both nodes).
- Node security group: `<SG_ID_2>`.

---

## 3) Managed database setup

### 3.1 Network prerequisites (planned)

```bash
aws rds create-db-subnet-group \
  --db-subnet-group-name claimdesk-db-subnets \
  --db-subnet-group-description "ClaimDesk DB subnets across us-west-2a/b/c" \
  --subnet-ids <SUBNET_ID_1> <SUBNET_ID_2> <SUBNET_ID_3> \
  --region us-west-2

aws rds describe-db-subnet-groups \
  --db-subnet-group-name claimdesk-db-subnets --region us-west-2
```

```bash
aws ec2 describe-security-groups --region us-west-2 \
  --filters Name=group-name,Values=claimdesk-rds-sg
```

The dedicated SG `claimdesk-rds-sg` (`<SG_ID_1>`) allows inbound TCP 5432 from `<SG_ID_2>` only. The database has no public endpoint.

### 3.2 Cluster creation (planned)

```bash
aws rds create-db-cluster \
  --db-cluster-identifier claimdesk-pg-cluster \
  --engine aurora-postgresql \
  --with-express-configuration \
  --enable-vpc-networking \
  --no-enable-internet-access-gateway \
  --db-subnet-group-name claimdesk-db-subnets \
  --vpc-security-group-ids <SG_ID_1> \
  --network-type IPV4 \
  --serverless-v2-scaling-configuration MinCapacity=0.5,MaxCapacity=4 \
  --master-username claimdesk_app \
  --backup-retention-period 1 \
  --no-deletion-protection \
  --tags Key=Project,Value=ClaimDesk \
  --region us-west-2
```

The master password is supplied from a secure local file / Secrets Manager value and is never echoed or written to git.

```bash
aws rds create-db-instance \
  --db-instance-identifier claimdesk-pg-reader-1 \
  --db-cluster-identifier claimdesk-pg-cluster \
  --engine aurora-postgresql \
  --db-instance-class db.serverless \
  --availability-zone us-west-2a \
  --tags Key=Project,Value=ClaimDesk \
  --region us-west-2
```

### 3.3 Database verification (planned)

```bash
aws rds describe-db-clusters \
  --db-cluster-identifier claimdesk-pg-cluster --region us-west-2 \
  --query 'DBClusters[0].[Status,Engine,EngineVersion,VPCNetworkingEnabled,InternetAccessGatewayEnabled,Endpoint,ReaderEndpoint,Port,BackupRetentionPeriod]' \
  --output table
```

Expected outcome: `available`, `aurora-postgresql` `17.9`, `VPCNetworkingEnabled=true`, `InternetAccessGatewayEnabled=false`, writer/reader endpoints as listed in section 1, port `5432`, backup retention `1` day.

```bash
aws rds describe-db-instances --region us-west-2 \
  --filters Name=db-cluster-id,Values=claimdesk-pg-cluster \
  --query 'DBInstances[*].[DBInstanceIdentifier,DBInstanceStatus,DBInstanceClass,AvailabilityZone,PubliclyAccessible,StorageEncryptionType]' \
  --output table
```

Expected outcome:

| Instance | Role | AZ | Access |
|---|---|---|---|
| `claimdesk-pg-cluster-instance-1` | writer | `us-west-2c` | private, `sse-rds` |
| `claimdesk-pg-reader-1` | reader | `us-west-2a` | private, `sse-rds` |

The application uses the default `postgres` database on the managed cluster through the writer endpoint.

---

## 4) Secrets and application configuration

Database credentials stay outside the repository. The production integration stores the connection URL in AWS Secrets Manager as `claimdesk/database` and synchronises it to the Kubernetes Secret at deploy time.

```bash
(
  set -euo pipefail

  DATABASE_URL=$(aws secretsmanager get-secret-value --region us-west-2 \
    --secret-id claimdesk/database \
    --query SecretString \
    --output text | \
    jq -er '.DATABASE_URL | select(type == "string" and length > 0)')

  printf '%s' "$DATABASE_URL" | \
    kubectl -n claimdesk create secret generic claimdesk-db-secret \
      --from-file=DATABASE_URL=/dev/stdin \
      --dry-run=client -o yaml | kubectl apply -f -
)

kubectl -n claimdesk rollout restart deployment/claimdesk
kubectl -n claimdesk rollout status deployment/claimdesk --timeout=180s
```

`DATABASE_URL` format:

```text
postgresql://claimdesk_app:<PASSWORD>@<RDS_WRITER_ENDPOINT>:5432/postgres?sslmode=require
```

Verification without revealing the value:

```bash
kubectl -n claimdesk get secret claimdesk-db-secret
kubectl -n claimdesk describe secret claimdesk-db-secret
kubectl -n claimdesk exec deployment/claimdesk -- python -c \
'import os; from urllib.parse import urlparse; print(urlparse(os.environ["DATABASE_URL"]).hostname)'
```

Expected hostname: `<RDS_WRITER_ENDPOINT>`.

---

## 5) Container image publishing (planned)

```bash
export AWS_PROFILE=bala-dharmaraju
export AWS_DEFAULT_REGION=us-west-2
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
```

Configure the named profile first if it does not exist.

```bash
docker build -t claimdesk:oregon-v1 ./claims-app
aws ecr get-login-password --profile bala-dharmaraju --region us-west-2 | \
  docker login --username AWS --password-stdin ${AWS_ACCOUNT_ID}.dkr.ecr.us-west-2.amazonaws.com
docker tag claimdesk:oregon-v1 \
  ${AWS_ACCOUNT_ID}.dkr.ecr.us-west-2.amazonaws.com/dev/claimdesk:oregon-v1
docker push ${AWS_ACCOUNT_ID}.dkr.ecr.us-west-2.amazonaws.com/dev/claimdesk:oregon-v1
```

Verification commands:

```bash
aws ecr describe-repositories --profile bala-dharmaraju --region us-west-2 \
  --repository-names dev/claimdesk
aws ecr describe-images --profile bala-dharmaraju --region us-west-2 \
  --repository-name dev/claimdesk --image-ids imageTag=oregon-v1
```

- Repository `dev/claimdesk`, scan-on-push enabled, AES256 encryption.
- Tag `oregon-v1`, digest `<IMAGE_DIGEST>`, size `<IMAGE_SIZE>` bytes.
- Image runs as non-root `appuser`.

---

## 6) Kubernetes application deployment

Manifests in `claims-app/k8s/`:

- `namespace.yaml` — `claimdesk`
- `configmap.yaml` — `APP_ENV=oregon`, `ENABLE_CRASH_ENDPOINT=false`
- `secret-template.yaml` — placeholder-only template
- `deployment.yaml` — 2 replicas, probes, resource requests/limits, non-root UID 10001, dropped capabilities, `RuntimeDefault` seccomp, preferred pod anti-affinity
- `service.yaml` — ClusterIP `80 -> 8000`
- `hpa.yaml` — autoscaling/v2
- `network-policy.yaml` — default-deny plus explicit allow rules

Apply order:

```bash
kubectl apply -f claims-app/k8s/namespace.yaml
kubectl apply -f claims-app/k8s/configmap.yaml
# create claimdesk-db-secret as shown in section 4
kubectl apply -f claims-app/k8s/deployment.yaml
kubectl apply -f claims-app/k8s/service.yaml
kubectl rollout status deployment/claimdesk -n claimdesk --timeout=180s
kubectl get all -n claimdesk -o wide
```

Runtime note: `app.main` calls `init_db()` during lifespan startup. With the managed database reachable, startup, readiness and liveness succeed and the expected log sequence is:

```text
INFO: Started server process [1]
INFO: Waiting for application startup.
INFO: Application startup complete.
INFO: Uvicorn running on http://0.0.0.0:8000
```

---

## 7) Metrics Server and Horizontal Pod Autoscaler

Install pinned Metrics Server and confirm metrics are available before applying the HPA:

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/download/v0.9.2/components.yaml
kubectl get deployment metrics-server -n kube-system
kubectl top nodes
kubectl top pods -n claimdesk
```

Apply and inspect the HPA:

```bash
kubectl apply -f claims-app/k8s/hpa.yaml
kubectl get hpa -n claimdesk
kubectl describe hpa claimdesk-hpa -n claimdesk
```

Configuration: `autoscaling/v2`, CPU average utilisation `70%`, `minReplicas=2`, `maxReplicas=4`, scale-up immediate, scale-down stabilisation `300s`.

Load generation and observation:

```bash
kubectl get hpa -n claimdesk -w
kubectl get pods -n claimdesk -w
kubectl top pods -n claimdesk
```

Expected behaviour: replica count rises from 2 towards 4 while CPU utilisation exceeds the 70% target, and returns to 2 after the load stops.

Light check through the Service:

```bash
SERVICE_IP=$(kubectl get svc claimdesk -n claimdesk \
  -o jsonpath='{.spec.clusterIP}')
for i in $(seq 1 10); do curl -s "http://${SERVICE_IP}/info"; echo; done
```

---

## 8) Kubernetes NetworkPolicies

Policy set in `claims-app/k8s/network-policy.yaml`:

| Policy | Purpose |
|---|---|
| `claimdesk-default-deny` | Isolates every pod in the `claimdesk` namespace for ingress and egress |
| `claimdesk-allow-ingress` | Allows TCP 8000 from approved `access=claimdesk-client` pods and from the two node IPs for kubelet probes |
| `claimdesk-allow-egress` | Allows DNS to `kube-system`/`k8s-app=kube-dns` and PostgreSQL TCP 5432 to the VPC CIDR |
| `claimdesk-client-allow-egress` | Allows approved client pods to reach ClaimDesk on TCP 8000 and CoreDNS |

Standard NetworkPolicy cannot use DNS names. The RDS writer endpoint resolves to private VPC addresses, so the egress rule is scoped to TCP 5432 inside `<VPC_CIDR>`; the dedicated RDS SG remains the primary database control.

Apply and verify:

```bash
kubectl apply -f claims-app/k8s/network-policy.yaml
kubectl get networkpolicy -A
kubectl get networkpolicy -n claimdesk
kubectl describe networkpolicy -n claimdesk
kubectl get pods -n claimdesk -o wide --show-labels
kubectl get svc -n claimdesk
kubectl get pods -n kube-system
```

Check application health after policy enforcement:

```bash
CLAIM_IP=$(kubectl get pods -n claimdesk -l app=claimdesk \
  -o jsonpath='{.items[0].status.podIP}')
curl --max-time 10 "http://${CLAIM_IP}:8000/health"
curl --max-time 10 "http://${CLAIM_IP}:8000/claims"
```

DNS and managed database connectivity:

```bash
kubectl -n claimdesk exec deployment/claimdesk -- python -c \
'import socket; print(socket.gethostbyname("kubernetes.default"))'

kubectl -n claimdesk exec deployment/claimdesk -- python -c \
'import socket; socket.create_connection(("<RDS_WRITER_ENDPOINT>",5432),timeout=5); print("Connection successful")'
```

Expected: `Connection successful`.

Unauthorised pod check:

```bash
RDS_HOST=<RDS_WRITER_ENDPOINT>
kubectl -n claimdesk run unauthorized-pod \
  --image=postgres:16 --restart=Never --command -- sleep 3600
kubectl -n claimdesk wait --for=condition=Ready pod/unauthorized-pod --timeout=120s
kubectl -n claimdesk exec unauthorized-pod -- \
  pg_isready -h "$RDS_HOST" -p 5432 -t 5
kubectl -n claimdesk delete pod unauthorized-pod --ignore-not-found
```

Expected: `no response` — the unlabelled pod is isolated by the default-deny policy.

Restricted internet egress:

```bash
kubectl -n claimdesk exec deployment/claimdesk -- python -c \
'import socket; socket.create_connection(("1.1.1.1",443),timeout=5)'
```

Expected: connection timeout/failure.

Expected network behaviour:

| Source | Destination | Port | Result |
|---|---|---|---|
| Approved client pod | ClaimDesk | 8000 | Allowed |
| Node probe | ClaimDesk | 8000 | Allowed |
| ClaimDesk | CoreDNS | 53 | Allowed |
| ClaimDesk | Managed PostgreSQL | 5432 | Allowed |
| Unauthorised pod | Managed PostgreSQL | 5432 | Denied |
| ClaimDesk | Internet | 443 | Denied |
| Other isolated pods | Other pods | Any | Denied |

---

## 9) Application and persistence validation

Expose the Service and exercise the existing API contracts:

```bash
kubectl -n claimdesk port-forward service/claimdesk 8080:80
```

```bash
curl http://localhost:8080/health
curl -i --max-time 10 http://localhost:8080/ready
curl http://localhost:8080/info
curl -X POST http://localhost:8080/claims \
  -H 'Content-Type: application/json' \
  -d '{"policy_number":"MM-POL-10234","customer_name":"Priya Nair","claim_type":"motor","amount":"45000.00","description":"Car damaged in a road accident"}'
curl -X POST http://localhost:8080/claims \
  -H 'Content-Type: application/json' \
  -d '{"policy_number":"MM-POL-10235","customer_name":"Sandeep Vig","claim_type":"motor","amount":"145000.00","description":"Vehicle damaged in an accident"}'
curl http://localhost:8080/claims | jq
```

Expected `/health`:

```json
{
  "status": "ok"
}
```

Expected claims: both records returned with `status: submitted`, ordered newest first.

Direct database verification (password read from Secrets Manager, never printed):

```bash
sudo apt-get install -y postgresql-client
RDS_HOST=<RDS_WRITER_ENDPOINT>
PGPASSWORD=$(aws secretsmanager get-secret-value --region us-west-2 \
  --secret-id claimdesk/database --query SecretString --output text | \
  jq -er '.password')
export PGPASSWORD
psql "host=${RDS_HOST} port=5432 dbname=postgres user=claimdesk_app sslmode=require" \
  -c '\dt' -c 'SELECT COUNT(*) FROM claims;'
unset PGPASSWORD
```

Self-healing:

```bash
kubectl -n claimdesk get pods
kubectl -n claimdesk delete pods -l app=claimdesk
kubectl -n claimdesk get pods -w
curl http://localhost:8080/claims | jq
```

Expected: replacement pods become Ready and the same claims remain available because data lives in the managed database.

---

## 10) Production database architecture reference

| Strategy | Benefit | Implementation note |
|---|---|---|
| Vertical scaling | More CPU/RAM for the writer | Increase the serverless max ACU or move to a larger instance class |
| Multi-AZ | AZ-level automatic failover | Aurora maintains cluster copies across AZs; applications reconnect to the same writer endpoint |
| Read replicas | Read scalability | The `claimdesk-pg-reader-1` reader serves read traffic; the app must route reads separately to benefit |
| Cross-region replica | Regional scale and DR | Provision in a second region with its own subnet group, SG and KMS key |
| Replica promotion | Disaster recovery | Promote a cross-region replica, update `DATABASE_URL`, synchronise the Secret, restart the Deployment |

```bash
aws rds promote-read-replica \
  --db-instance-identifier claimdesk-cross-region-replica \
  --region us-west-2
```

Standard PostgreSQL does not provide active-active cross-region writes; promotion is a deliberate DR action.

---

## 11) Evidence log

Reference local results (2026-12-18; rerun in your environment):

- `python -m compileall claims-app/app claims-app/scripts claims-app/tests` — passed.
- `docker build -t claimdesk:oregon-v1 ./claims-app` — passed, non-root `appuser`.
- Local throwaway Postgres + `pytest -q` — **4 passed**.
- AWS identity: account `${AWS_ACCOUNT_ID}`, IAM identity `<YOUR_IAM_IDENTITY>`; credentials held outside the repository.

Reference AWS results (2026-12-18; not verified in Oregon):

- Both EC2 nodes running in `us-west-2`, Kubernetes packages aligned to `v1.37.4`.
- DB subnet group `claimdesk-db-subnets` and SG `claimdesk-rds-sg` present.
- `claimdesk-pg-cluster` available, private, encrypted, writer + reader across two AZs.
- ECR repository `dev/claimdesk` and tag `oregon-v1` present with the digest recorded above.

Validation commands and expected results for HPA, NetworkPolicy and API persistence are documented in sections 7–9. No credential values or decoded Secret data appear in this file.
