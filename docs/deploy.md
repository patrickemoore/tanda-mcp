# Deploy remote mode to Google Cloud Run

`infra/` is an OpenTofu configuration that runs `tanda-mcp --remote` on Cloud Run with a hard
spending cap. It is meant for one organisation, in a Google Cloud project used only for this.

It pulls the image the release publishes to GHCR. The maintainer's own instance has run from this
configuration since 0.1.1.

## What it creates

- A Cloud Run service (0–1 instances, 512 MiB) running the MCP server.
- An Artifact Registry remote repository for `ghcr.io`, since Cloud Run can't pull from GHCR.
- Secret Manager entries for the Tanda client secret and the token sealing key.
- A budget, a Pub/Sub topic and the `billing-killswitch` function that detaches billing.

Expected cost is USD 0 a month in `us-central1`, `us-east1` or `us-west1`; the breakdown and the
free-tier limits it relies on are in [cost.md](cost.md).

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

## Organisations with domain-restricted sharing

If the project sits in a Google Workspace organisation that enforces
`iam.allowedPolicyMemberDomains`, two grants are refused: `allUsers` as Cloud Run invoker (the
public endpoint) and Google's budget service account on the Pub/Sub topic (the spending cap).
Override the policy on this project only, then apply again:

```sh
printf 'name: projects/PROJECT_ID/policies/iam.allowedPolicyMemberDomains\nspec:\n  rules:\n  - allowAll: true\n' > policy.yaml
gcloud org-policies set-policy policy.yaml
```

`gcloud org-policies delete iam.allowedPolicyMemberDomains --project PROJECT_ID` puts the
organisation's policy back.
