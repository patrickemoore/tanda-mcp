# Cost

Running `tanda-mcp` on your own computer (stdio, the default) costs nothing. This page is about
remote mode on Google Cloud ([deploy.md](deploy.md)), where the target is USD 0 a month.

| Component | Expected bill | Free-tier limit it relies on |
| --- | --- | --- |
| Cloud Run service, 0–1 instances, 1 vCPU, 512 MiB, scale to zero | 0 | 2M requests, 180k vCPU-seconds, 360k GiB-seconds a month (us-central1, us-east1, us-west1) |
| Artifact Registry remote repo for `ghcr.io`, keeps 2 versions | 0 | 0.5 GB storage |
| Secret Manager: Tanda client secret, sealing key | 0 | 6 active secret versions |
| Pub/Sub budget topic | 0 | 10 GB of messages a month |
| `billing-killswitch` Cloud Function | 0 | 2M invocations a month |
| Cloud Storage bucket for the function source | 0 | 5 GB in a US region |

## Hard limit

A budget (default 1, in the billing account's currency) publishes spend to Pub/Sub. When spend
reaches it, the kill-switch function unlinks billing, which stops every paid service in the
project. Max one instance keeps any burst small.

Google reports costs hours after they are incurred, so spend can overshoot the budget before the
switch fires. After it fires, relink billing in the console and apply again.

## Organisation policy override

In a Google Workspace organisation that enforces `iam.allowedPolicyMemberDomains`, the budget's
service account and the public `allUsers` invoker are refused. The policy is overridden
(`allowAll`) on this project only; [deploy.md](deploy.md#organisations-with-domain-restricted-sharing)
has the commands.
