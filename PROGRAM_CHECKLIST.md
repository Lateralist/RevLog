## Reverse Logistics & WMS – Program Checklist (UK)

Use the checkboxes to track progress. Add owner and due date inline where helpful.

Legend: [ ] = open, [x] = done, [-] = not required/descoped

### 1) Foundations & Platform
- [ ] Confirm tenants, daily volumes, peaks, SLAs
- [ ] Choose runtime stack (services, UI) and persistence choices
- [ ] Provision platform (AKS, Postgres, Kafka/Redpanda, Redis, S3/Blob)
- [ ] Set up CI/CD (GitHub Actions), GitOps (ArgoCD)
- [ ] Data residency (UK South/West) and GDPR plan approved
- [ ] Canonical data model v1 (Tenant, RMA, ReturnItem, Parcel, InventoryItem, Inspection, Disposition, Refund, etc.)
- [ ] Schema Registry + AsyncAPI/OpenAPI repositories created

### 2) Eventing & Integration Patterns
- [ ] Event catalog agreed (ReturnRequested, LabelGenerated, ParcelDeliveredToDC, ItemReceivedAtInbound, InspectionCompleted, DispositionDecided, InventoryAdjusted, RefundApproved, RefundIssued)
- [ ] Outbox/inbox patterns implemented for producers/consumers
- [ ] Idempotency keys and dedupe strategy
- [ ] DLQs + retry policy + backoff configured

### 3) Observability & Security
- [ ] OpenTelemetry tracing across services and gateway
- [ ] Metrics (RED/USE) and dashboards in Grafana
- [ ] Structured logs with correlation IDs
- [ ] OIDC (Auth0/Azure AD), RBAC, tenant scoping
- [ ] mTLS between services, Secrets in Key Vault
- [ ] PII minimization and data retention policies

### 4) Compliance & Tax (UK)
- [ ] VAT handling for refunds validated with Finance
- [ ] WEEE/EPR data capture fields and evidence storage
- [ ] Waste Transfer Note generation/export
- [ ] Audit trail coverage review

### 5) Environments & Runbooks
- [ ] Dev/UAT/Prod environments ready with seeded data
- [ ] GitOps workflows documented
- [ ] SRE runbooks and on-call playbooks

### 6) UI Applications
- [ ] Admin console (tenant config, roles, rules)
- [ ] Operations console: Returns intake, Inbound receiving, Inspection/Grading, Disposition
- [ ] Image capture/evidence upload flows

---

## MVP Service Slice (Build/Deploy/Operate)

For each service: [ ] Scaffold  [ ] API/Events  [ ] Storage  [ ] Tests  [ ] Deploy  [ ] Observability  [ ] Security review

- Identity & Tenant
  - [ ] Scaffold  [ ] API/Events  [ ] Storage  [ ] Tests  [ ] Deploy  [ ] Observability  [ ] Security review
- Customer & Orders Gateway
  - [ ] Scaffold  [ ] API/Events  [ ] Storage  [ ] Tests  [ ] Deploy  [ ] Observability  [ ] Security review
- RMA & Returns Orchestration
  - [ ] Scaffold  [ ] API/Events  [ ] Storage  [ ] Tests  [ ] Deploy  [ ] Observability  [ ] Security review
- Labeling & Carrier Integration (Royal Mail first)
  - [ ] Royal Mail OBA + manifesting
  - [ ] Labels, tracking webhooks
  - [ ] DPD integration (phase 2)
- Inbound Receiving (WMS)
  - [ ] RMA/ASN check-in, dock assignment, receive to quarantine
- Inspection & Grading
  - [ ] Grading rules, photo evidence
- Disposition & Recommerce
  - [ ] Rules engine (restock/refurbish/recycle/resell)
- Inventory
  - [ ] Quarantine to available, adjustments
- Finance & Refunds
  - [ ] Refund authorization, PSP/ERP posting
- Reporting (lightweight)
  - [ ] Returns funnel, carrier performance, refund cycle time
- Integration Hub
  - [ ] OMS/ERP read models, webhooks, SFTP/CDC as needed

---

## Carriers & Logistics
- [ ] Royal Mail: account/OBA, labels, manifests, tracking ingest
- [ ] DPD: labels, tracking, webhooks
- [ ] Evri/Yodel/UPS: backlog grooming and prioritization
- [ ] CN22/CN23 where applicable

---

## Reliability Readiness
- [ ] Load/perf targets documented and tested
- [ ] Chaos testing plan
- [ ] Capacity and backpressure strategy validated

---

## Analytics & Reporting
- [ ] Data model for ops analytics (returns funnel, dwell times)
- [ ] Dashboards for operations and finance
- [ ] Export pipelines to data warehouse (if any)

---

## 90-Day Milestones

### Weeks 1–3
- [ ] Domain event catalog and schemas approved
- [ ] MVP service contracts (OpenAPI/AsyncAPI) published
- [ ] Platform bootstrap (AKS, CI/CD, Kafka, Postgres) complete

### Weeks 4–7
- [ ] Implement RMA/Orchestration, Carrier (Royal Mail), Inbound, Inventory
- [ ] E2E happy path proven for one tenant in UAT

### Weeks 8–10
- [ ] Inspection/Disposition implemented
- [ ] Refunds integration to PSP/ERP
- [ ] Observability and audit hardening

### Weeks 11–13
- [ ] UAT with live carrier webhooks
- [ ] Performance tuning and scale tests
- [ ] Add DPD integration
- [ ] Compliance exports finalized
- [ ] Go-live readiness review

---

## Open Clarifications
- [ ] Tenants and volumes (numbers, peaks)
- [ ] Carriers priority (Royal Mail, DPD, others)
- [ ] OMS/ERP systems for phase 1
- [ ] PSPs (Adyen/Stripe) and refund flow specifics
- [ ] Facilities count, dock capacity, scanning hardware
- [ ] Grading scales and photo evidence policy

---

## Notes & Decisions Log
- Date | Decision | Owner | Link
- ______________________________________________



