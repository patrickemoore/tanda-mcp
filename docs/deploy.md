# Deploy remote mode to Google Cloud Run

`infra/` is an OpenTofu configuration that runs `tanda-mcp --remote` on Cloud Run with a hard
spending cap. It is meant for one organisation, in a Google Cloud project used only for this.

It has passed `tofu validate` and tflint but has **not yet been applied to a real Google Cloud
project**, and it pulls the image that the 0.1.0 release publishes to GHCR, so it can't work
before that release exists.

## What it creates

| Resource | Why | Expected cost |
| --- | --- | --- |
| Cloud Run service, 0–1 instances, 512 MiB | the MCP server | free tier (2M requests/month) |
| Artifact Registry remote repo for `ghcr.io` | Cloud Run can't pull from GHCR directly | free tier (0.5 GB), keeps 2 versions |
| Secret Manager: Tanda client secret, sealing key | secrets out of env files | free tier (6 versions) |
| Budget → Pub/Sub → `billing-killswitch` function | hard stop at `budget_amount` (default 1, in `budget_currency`) | free tier |

Target: USD 0 a month. Use `us-central1`, `us-east1` or `us-west1` for Cloud Run's always-free tier.

## Steps (about 10 minutes the first time)

1. Create a Google Cloud project with billing linked, and install OpenTofu and `gcloud`.
   Run `gcloud auth application-default login`.
2. Create a Tanda OAuth application (see [remote.md](remote.md#setup)). You can leave the redirect
   URI blank for now.
3. `cd infra && cp terraform.tfvars.example terraform.tfvars` and fill it in.
4. `tofu init && tofu apply`
5. Copy the `tanda_redirect_uri` output into the Tanda OAuth application, and add the `mcp_url`
   output as a custom connector in Claude or ChatGPT.

## The spending cap, honestly

The budget publishes spend to Pub/Sub; when spend reaches the cap the function unlinks billing,
which stops every paid service in the project. Two caveats:

- **Billing data lags.** Google reports costs hours after they are incurred, so spend can overshoot
  the cap before the switch fires. Max one instance and scale to zero keep any overshoot small.
- **Unlinking billing is drastic.** Services stop until you relink billing in the console. That is
  the point, and why the project should hold nothing else.

## State contains secrets

The Tanda client secret and generated sealing key are in the OpenTofu state. Keep `terraform.tfstate`
private (it is git-ignored), or use an encrypted remote backend. Rotating the sealing key
(`tofu apply -replace=random_bytes.seal_key`) signs every user out.
