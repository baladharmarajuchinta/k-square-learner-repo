# Day 3 Field Report: ClaimDesk's Server, Built from Code

**Project:** ClaimDesk – Insurance Claims Management System  
**Track:** FDE Engineering | Infrastructure as Code  
**Date:** 16 December 2026  
**Client:** Meridian Mutual  
**Prepared by:** Chinta Bala Dharmaraju  
**AWS Region:** us-west-2 (Oregon)

## 1. Summary for Ramesh

I demonstrated that ClaimDesk's infrastructure can be rebuilt from Terraform configuration without manually recreating AWS resources.

The fresh rebuild created all three required resources in 48.740 seconds. The automated startup script reported completion approximately 75.54 seconds after the server booted.

The Security Group restricts incoming web traffic to the authorized laptop's public IP address. The database does not expose a public port.

Terraform's final plan reported no differences between the configuration and deployed infrastructure.

Infrastructure reproducibility was verified, although application-level HTTP testing remains unconfirmed.

## 2. What I did

### Job A: A home for claim documents

**My plan line:**

`Plan: 1 to add, 0 to change, 0 to destroy.`

I added a Terraform configuration file named `storage.tf` to provision an Amazon S3 bucket for claim documents.

The bucket was created without replacing or modifying the existing server or Security Group.

**Why it matters to Meridian:**

Claim documents should have a storage lifecycle independent of the application server. Object storage provides a foundation for managing documents separately from temporary compute infrastructure.

The bucket was provisioned and verified. Application integration with the bucket was outside this exercise.

### Job B: Somebody left the door open

**What Terraform plan showed me:**

`Plan: 0 to add, 1 to change, 0 to destroy.`

Terraform detected an additional Security Group ingress rule that had been introduced manually through the AWS CLI.

For safety, I used a reserved documentation IP address instead of opening the server to the entire internet.

Terraform removed the unexpected rule during remediation. A subsequent plan confirmed that no differences remained.

The public-access and mobile-network tests from the original exercise were not performed.

**What I would ask before closing the door at a real client:**

- Who introduced the additional access rule?
- Was it approved through the client's change-management process?
- Does any legitimate application or business service depend on it?
- Would removing it interrupt an existing business operation?

I would investigate the change and obtain the appropriate authorization before remediation.

### Job C: The handover test

**How long the rebuild took:**

| Measurement | Observed result |
|---|---|
| Resources destroyed | 3 |
| Resources recreated | 3 |
| Terraform rebuild time | 48.740 seconds |
| Startup script completion | 75.54 seconds after boot |
| Final infrastructure drift | None |

I destroyed the original lab infrastructure and cloned a fresh copy of the application repository into a separate handover directory.

I restored the additional S3 configuration and recreated the environment using Terraform without copying the previous Terraform state.

The EC2 instance, Security Group and S3 bucket were recreated successfully.

**What came back, and what did not:**

The infrastructure configuration and automated application deployment process came back.

The server received a new instance identity and public IP address. The S3 bucket was also newly created.

Terraform configuration is not a database or document backup. Existing claim records would require a separate backup and restoration process.

EC2 health checks passed and the startup script reported completion. However, I did not independently verify the expected empty claims response through the HTTP API.

### Additional exercise: Job D — Resource replacement

I temporarily changed the application environment from `dev` to `demo`.

Terraform produced the following plan:

`Plan: 1 to add, 0 to change, 1 to destroy.`

The server configuration requires replacement when its startup script changes.

This demonstrated how immutable infrastructure works: a changed server configuration can result in a new server rather than an in-place modification.

I did not apply the replacement plan.

I restored the original configuration, validated it and confirmed that Terraform reported no changes.

## 3. One risk I see

The PostgreSQL database runs on the same EC2 instance as the application.

If the server is destroyed or replaced, locally stored database information may be lost.

For an insurance company, losing claim records could interrupt claim processing and create operational and compliance problems.

Before approving a server replacement, I would verify database backups, retention policies and recovery procedures.

For production, I would recommend separating the database from the application server and implementing tested backup and recovery procedures.

## 4. How I used AI

**The most useful question I asked, and what I learned:**

I asked why changing a small application configuration could cause Terraform to replace an entire EC2 instance.

I learned that the server's startup script is part of its configuration and that the replacement setting instructs Terraform to create a new instance when that script changes.

**One thing the AI told me that I checked in my own terminal:**

AI explained that Terraform could detect manually introduced Security Group changes.

I verified this by adding a temporary ingress rule, running Terraform plan and observing that Terraform proposed removing the unexpected rule.

After remediation, Terraform reported no differences.

## 5. One problem I hit

The corporate FortiGuard web filter blocked access to the ClaimDesk Swagger URL during the initial deployment.

I investigated the infrastructure instead of unnecessarily changing the Security Group.

I checked the EC2 status, startup logs and Terraform configuration. The infrastructure checks passed.

I also encountered command errors when Windows PowerShell commands were entered into the Ubuntu terminal. I identified that these commands belonged to a different operating system.

Application-level verification remains pending through an approved network.

## Final outcome

The practical exercises demonstrated incremental provisioning, infrastructure drift detection, reproducibility and resource replacement using Terraform.

The final configuration was validated successfully, and Terraform reported no infrastructure changes were required.

The environment is suitable as a learning and demonstration setup. Additional security, data protection, monitoring and application verification are required before production use.