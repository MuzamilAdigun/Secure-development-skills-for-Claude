# Infrastructure and CI/CD rules

Read this file before writing or changing a Dockerfile, a Kubernetes manifest, infrastructure-as-code (Terraform or equivalent) or a CI/CD pipeline definition.
Examples use Docker, GitHub Actions, Kubernetes and Terraform on AWS, but every rule applies to the equivalent tool or cloud; `<...>` placeholders stand for real values that must be looked up, never invented.

### INF-01 — Containers run as non-root with a minimal runtime
[A02:2025 · ASVS V15.2 · SSDF PW.9]

**Rule:** Set a numeric non-root `USER` (UID:GID, so an orchestrator can verify it) in the final stage of every image, and build that stage from a runtime-only base through a multi-stage build so it ships no compiler, package manager or shell. Leave application files owned by root so the runtime user cannot rewrite them.

**Avoid:**
```dockerfile
FROM node:24@sha256:<digest>
WORKDIR /app
COPY . .
RUN npm ci
CMD ["node", "server.js"]
```

**Do:**
```dockerfile
FROM node:24-slim@sha256:<digest> AS build
WORKDIR /app
COPY . .
RUN npm ci --omit=dev
FROM gcr.io/distroless/nodejs24-debian13@sha256:<digest>
WORKDIR /app
COPY --from=build /app /app
USER 10001:10001
CMD ["/app/server.js"]
```

**Verify:** `docker inspect --format '{{.Config.User}}' <image>` prints a non-zero numeric UID (not empty, `0` or `root`), and `docker run --rm --entrypoint sh <image>` fails because the image has no shell.

### INF-02 — Pinned minimal base images
[A03:2025 · ASVS V15.2 · SSDF PW.4]

**Rule:** Start every stage from an official or organization-approved minimal image (slim, distroless, scratch) referenced as tag plus `@sha256:` digest; never `latest`, a bare tag, or a general-purpose OS image with the runtime installed by hand. Read the digest from the registry (`docker buildx imagetools inspect <image>:<tag>`), never from memory, and let an update bot (Dependabot, Renovate) propose the bumps.

**Avoid:**
```dockerfile
FROM ubuntu:latest
RUN apt-get update && apt-get install -y nodejs npm
```

**Do:**
```dockerfile
FROM node:24-slim@sha256:<digest>
```

**Verify:** `grep -iE '^FROM' Dockerfile` shows `@sha256:` on every line that is not `scratch` or an earlier stage name, and `trivy image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 <image>` exits 0 (without `--exit-code` it exits 0 even with findings).

### INF-03 — No secrets in images, layers or build arguments
[A02:2025 · ASVS V13.3 · CWE-200]

**Rule:** Pass build-time credentials only through secret mounts (`RUN --mount=type=secret`); never through `ARG`, `ENV`, `COPY`, or a file that a later `RUN rm` deletes, because each stays readable in the image layers or history. Exclude `.env`, keys and `.git` with `.dockerignore`, and inject runtime secrets when the container starts (INF-15).

**Avoid:**
```dockerfile
ARG NPM_TOKEN
ENV NPM_TOKEN=${NPM_TOKEN}
COPY .env ./
RUN npm ci
```

**Do:**
```dockerfile
# syntax=docker/dockerfile:1
# built with: docker build --secret id=npm_token,env=NPM_TOKEN .
# .npmrc holds only a reference: //registry.npmjs.org/:_authToken=${NPM_TOKEN}
COPY package.json package-lock.json .npmrc ./
RUN --mount=type=secret,id=npm_token,env=NPM_TOKEN npm ci
```

**Verify:** `docker history --no-trunc <image>` and `trivy image --image-config-scanners secret <image>` (file secret scanning is on by default; the flag adds the image configuration and history) show no credential, and `docker inspect --format '{{.Config.Env}}' <image>` lists no secret variable.

### INF-04 — No public exposure by default
[A02:2025 · CWE-284 · SSDF PW.9]

**Rule:** Create datastores, buckets, admin interfaces, cluster APIs and internal services with no public address, public ACL or public policy, and write ingress rules that name a source (security group or private CIDR) and a port. `0.0.0.0/0` or `::/0` is allowed only on the load balancer or gateway that the threat model lists as an entry point.

**Avoid:**
```hcl
resource "aws_vpc_security_group_ingress_rule" "db" {
  security_group_id = aws_security_group.db.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}
# and on aws_db_instance.main: publicly_accessible = true
```

**Do:**
```hcl
resource "aws_vpc_security_group_ingress_rule" "db" {
  security_group_id            = aws_security_group.db.id
  referenced_security_group_id = aws_security_group.app.id
  ip_protocol                  = "tcp"
  from_port                    = 5432
  to_port                      = 5432
}
# and on aws_db_instance.main: publicly_accessible = false, in private subnets
```

**Verify:** `grep -rnE '0\.0\.0\.0/0|::/0' --include='*.tf' .` lists only the load balancer or gateway rules named in the threat model; an IaC scan (`trivy config .` or `checkov -d .`) reports no public-exposure finding (scanners only know a few ports, so this alone is not proof); `aws rds describe-db-instances --query 'DBInstances[].PubliclyAccessible'` returns only `false`; and from outside the VPC `nc -vz <db-endpoint> 5432` times out.

### INF-05 — Encryption at rest and in transit
[A04:2025 · ASVS V12.1 · ASVS V12.2 · ASVS V12.3]

**Rule:** Enable encryption at rest with a managed key on every datastore, volume, bucket, backup and log store, and serve every listener and service-to-service connection over TLS 1.2 or later, with plain HTTP limited to a redirect. Set the TLS policy explicitly: provider defaults can still accept TLS 1.0 (Terraform's default for an AWS listener is `ELBSecurityPolicy-2016-08`).

**Avoid:**
```hcl
resource "aws_lb_listener" "web" {
  load_balancer_arn = aws_lb.web.arn
  port              = 80
  protocol          = "HTTP" # default_action forwards plaintext to the app
}
# and on aws_db_instance.main: storage_encrypted not set (unencrypted)
```

**Do:**
```hcl
resource "aws_lb_listener" "web" {
  load_balancer_arn = aws_lb.web.arn
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS13-1-2-Res-PQ-2025-09"
  certificate_arn   = aws_acm_certificate.web.arn
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.app.arn
  }
}
# port 80 listener: default_action { type = "redirect" } holding redirect { port = "443", protocol = "HTTPS", status_code = "HTTP_301" }
# and aws_db_instance.main sets storage_encrypted = true and kms_key_id
```

**Verify:** `aws rds describe-db-instances --query 'DBInstances[].StorageEncrypted'` returns only `true`; `curl -sI http://<host>` answers 301 to `https://`; `aws elbv2 describe-listeners --load-balancer-arn <arn> --query 'Listeners[].SslPolicy'` returns only the chosen policy, and `openssl s_client -connect <host>:443 -tls1_1 -cipher 'ALL:@SECLEVEL=0'` fails the handshake (without the `-cipher` override OpenSSL 3 refuses TLS 1.1 itself and the check proves nothing).

### INF-06 — Least-privilege IAM, no wildcards
[A01:2025 · A02:2025 · ASVS V13.2]

**Rule:** Give each workload, pipeline and human role its own identity and grant it only the named actions it calls on the named resources it uses: no service-wide or prefix wildcard in actions (`s3:*`, `s3:Get*`), no `*` as a whole resource or principal, and no built-in admin or owner role; a `*` is acceptable only as the tail of a named resource path (the objects under one bucket or prefix). Where an API accepts only `*` as resource, restrict the statement with conditions and say why in a comment; scope trust policies the same way.

**Avoid:**
```hcl
data "aws_iam_policy_document" "app" {
  statement {
    actions   = ["s3:*"]
    resources = ["*"]
  }
}
```

**Do:**
```hcl
data "aws_iam_policy_document" "app" {
  statement {
    actions   = ["s3:GetObject", "s3:PutObject"]
    resources = ["${aws_s3_bucket.uploads.arn}/*"]
  }
}
```

**Verify:** `grep -rnE '"[^"]*\*[^"]*"' --include='*.tf' .` lists only resource-path tails and commented exceptions, `aws accessanalyzer validate-policy --policy-type IDENTITY_POLICY --policy-document file://policy.json` returns no `SECURITY_WARNING` or `ERROR`, and the role gets `AccessDenied` outside its grant.

### INF-07 — Secrets management and state files
[A02:2025 · ASVS V13.3 · CWE-200]

**Rule:** Keep secrets only in a secrets manager and resolve them at deploy or run time; never in code, variable defaults, committed `*.tfvars`, outputs, pipeline logs or plain manifests. Treat IaC state as a secret: Terraform state and plan files hold every resource attribute, passwords included, in plaintext (`sensitive = true` only hides CLI output), so keep state in an encrypted, locked, access-restricted remote backend, never in git or build artifacts, and prefer provider-managed, ephemeral or write-only secret arguments that never reach state.

**Avoid:**
```hcl
variable "db_password" { default = "<real-password>" }
resource "aws_db_instance" "main" {
  password = var.db_password # also lands in the local terraform.tfstate committed to git
}
```

**Do:**
```hcl
terraform {
  backend "s3" {
    bucket       = "example-tfstate-prod" # private, versioned, readable only by the deploy role
    key          = "app/terraform.tfstate"
    region       = "eu-west-1"
    encrypt      = true
    use_lockfile = true
  }
}
resource "aws_db_instance" "main" {
  manage_master_user_password = true # generated and kept in Secrets Manager, never in state; backups and deletion protection: INF-17
}
```

**Verify:** `git ls-files | grep -F .tfstate` prints nothing, `terraform state pull | grep -c '<known-secret-value>'` prints 0, and a secret scanner (gitleaks, trufflehog) over the full history reports no finding.

### INF-08 — Minimal pipeline permissions
[A03:2025 · SSDF PO.5 · SSDF PS.1]

**Rule:** Set the pipeline token to no permissions at the top of every workflow and grant each job only the scopes its steps use; never `write-all`, and never rely on the repository default, which can be read-write. Apply the same per-job scoping to deploy credentials, job tokens and runner access on other CI systems.

**Avoid:**
```yaml
permissions: write-all
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - run: npm test
```

**Do:**
```yaml
permissions: {}
jobs:
  test:
    runs-on: ubuntu-latest
    permissions: { contents: read }
    steps:
      - uses: actions/checkout@<full-commit-sha> # vX.Y.Z
        with: { persist-credentials: false }
      - run: npm ci && npm test
```

**Verify:** `grep -rLE '^permissions: *\{\} *(#.*)?$' .github/workflows` prints nothing, `grep -rnE '(read|write)-all' .github/workflows` prints nothing, and `zizmor .` reports no `excessive-permissions` finding.

### INF-09 — Pipeline components pinned by commit SHA
[A03:2025 · A08:2025 · SSDF PO.3 · SSDF PW.4]

**Rule:** Reference every third-party pipeline component (actions, reusable workflows, orbs, templates, job images) by an immutable identifier, a full 40-character commit SHA with the version in a trailing comment or an image digest, and check a published checksum for anything a step downloads. Look the SHA up (`gh api repos/<owner>/<repo>/commits/tags/<tag> --jq .sha`); never write one from memory.

**Avoid:**
```yaml
steps:
  - uses: actions/checkout@v4
  - run: curl -fsSL https://example.com/install.sh | sh
```

**Do:**
```yaml
steps:
  - uses: actions/checkout@<full-commit-sha> # vX.Y.Z
  - run: |
      curl -fsSLo tool.tgz https://example.com/tool-1.4.2.tgz
      echo "<published-sha256>  tool.tgz" | sha256sum --check
```

**Verify:** `grep -rh 'uses:' .github/workflows | grep -vE '@[0-9a-f]{40}( |$)|uses: \./|@sha256:'` prints nothing, `grep -rnE '^\s*(image|container):\s*[^ {#]+' .github/workflows | grep -v '@sha256:'` prints nothing, and `zizmor --pedantic .` reports no `unpinned-uses` or `unpinned-images` finding.

### INF-10 — Pipeline secrets, OIDC and untrusted input
[A03:2025 · A05:2025 · ASVS V13.3 · CWE-78 · SSDF PO.5]

**Rule:** Pipelines triggered by untrusted contributions get no secrets and no write token. Run untrusted pull-request code only under `pull_request` (read-only token, no secrets); never check it out or build it under `pull_request_target`, `workflow_run` or `issue_comment`, never set `allow-unsafe-pr-checkout: true`, and never interpolate attacker-controlled event fields (PR title, body, branch name, commit message) into a `run:` script or any input evaluated as code: pass them through `env:` and quote the shell variable. Get cloud access through OIDC short-lived credentials, not stored long-lived keys: the trust policy matches the audience and the exact subject claim, never a wildcard (repository plus protected environment, or repository plus branch when the job has no environment). A job that sets an environment carries no branch in its subject, so restrict that environment to the release branch and require review; read the subject format from a real token (newer repositories include owner and repository IDs) instead of assuming it. Scope each remaining secret to the one step and protected environment that needs it.

**Avoid:**
```yaml
on: pull_request_target
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<full-commit-sha> # vX.Y.Z
        with: { ref: "${{ github.event.pull_request.head.sha }}" }
      - run: echo "Testing ${{ github.event.pull_request.title }}" && npm ci && npm test
        env:
          AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
```

**Do:**
```yaml
on: [pull_request, push] # pull_request: fork code gets a read-only token and no secrets
permissions: {}
jobs:
  test:
    runs-on: ubuntu-latest
    permissions: { contents: read }
    steps:
      - uses: actions/checkout@<full-commit-sha> # vX.Y.Z
        with: { persist-credentials: false }
      - run: echo "Testing $PR_TITLE" && npm ci && npm test
        env:
          PR_TITLE: ${{ github.event.pull_request.title }}
  deploy:
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    needs: test
    runs-on: ubuntu-latest
    environment: production
    permissions: { id-token: write, contents: read }
    steps:
      - uses: aws-actions/configure-aws-credentials@<full-commit-sha> # vX.Y.Z
        with: { role-to-assume: "arn:aws:iam::<account-id>:role/deploy", aws-region: eu-west-1 }
# Trust policy of that role: StringEquals on both claims (never StringLike or "*"); environment "production" has required reviewers and deploys from main only
#   "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
#   "token.actions.githubusercontent.com:sub": "repo:<org>/<repo>:environment:production"
```

**Verify:** A fork pull request titled `$(id)` prints the title literally in the job log and its run has no secret available; `zizmor .` reports no `template-injection` or `dangerous-triggers` finding; the deploy role's trust policy has `StringEquals` on `token.actions.githubusercontent.com:aud` and on one exact `token.actions.githubusercontent.com:sub`; repository and organization secrets hold no long-lived cloud key.

### INF-11 — Lockfiles, dependency audit and SBOM
[A03:2025 · ASVS V15.1 · ASVS V15.2 · SSDF PW.4 · SSDF PS.3 · SSDF RV.1]

**Rule:** Commit the lockfile and install only from it in frozen mode (`npm ci`, `pnpm install --frozen-lockfile`, `pip install --require-hashes`, `cargo build --locked`), and fail the pipeline on known vulnerabilities at or above the agreed severity. Generate an SBOM (CycloneDX or SPDX) for every release artifact and publish it with the release.

**Avoid:**
```yaml
steps:
  - run: npm install
```

**Do:**
```yaml
steps:
  - run: npm ci
  - run: npm audit signatures
  - run: npm audit --audit-level=high
  - run: npm sbom --sbom-format cyclonedx > sbom.cdx.json
```

**Verify:** `git ls-files package-lock.json` lists the lockfile; changing a version in `package.json` without updating the lock makes `npm ci` fail; adding a dependency with a known high-severity advisory fails the audit step; the release carries `sbom.cdx.json`.

### INF-12 — Artifact signing and provenance
[A03:2025 · A08:2025 · SSDF PS.2 · SSDF PS.3]

**Rule:** Push each release artifact once, identify it by digest, and attach a signature or signed build-provenance attestation produced with the pipeline's OIDC identity (Sigstore cosign keyless, or the platform's attestation service); promote that same digest through environments instead of rebuilding. Deploy tooling or cluster admission must verify the signer identity and reject anything unsigned or referenced only by a mutable tag.

**Avoid:**
```yaml
steps:
  - run: docker build -t ghcr.io/acme/app:latest . && docker push ghcr.io/acme/app:latest
  - run: kubectl set image deployment/app app=ghcr.io/acme/app:latest
```

**Do:**
```yaml
permissions: { contents: read, packages: write, id-token: write, attestations: write, artifact-metadata: write } # on the release job, not the workflow
steps:
  - uses: actions/checkout@<full-commit-sha> # vX.Y.Z
    with: { persist-credentials: false }
  - uses: docker/login-action@<full-commit-sha> # vX.Y.Z
    with: { registry: ghcr.io, username: "${{ github.actor }}", password: "${{ secrets.GITHUB_TOKEN }}" }
  - id: push
    uses: docker/build-push-action@<full-commit-sha> # vX.Y.Z
    with: { context: ".", push: true, tags: "ghcr.io/acme/app:${{ github.sha }}" }
  - uses: actions/attest@<full-commit-sha> # vX.Y.Z (v4 or later: build provenance is the default predicate)
    with:
      subject-name: ghcr.io/acme/app
      subject-digest: ${{ steps.push.outputs.digest }} # deploy this digest, never the tag
      push-to-registry: true
```

**Verify:** `gh attestation verify oci://ghcr.io/acme/app@sha256:<digest> --repo acme/app --signer-workflow acme/app/.github/workflows/release.yml` (or `cosign verify <image>@sha256:<digest> --certificate-identity=<workflow-identity> --certificate-oidc-issuer=https://token.actions.githubusercontent.com`) succeeds for the released digest and fails for an image built outside the pipeline or signed by another workflow.

### INF-13 — Kubernetes workload hardening
[A02:2025 · CWE-770 · SSDF PW.9]

**Rule:** Give every pod a restrictive security context: non-root, no privilege escalation, all capabilities dropped, `RuntimeDefault` seccomp, read-only root filesystem, CPU and memory limits, no service-account token unless the workload calls the cluster API, and no `privileged`, host namespaces or `hostPath`. Enforce it per namespace with the `restricted` Pod Security level (`pod-security.kubernetes.io/enforce: restricted`) and a default-deny NetworkPolicy.

**Avoid:**
```yaml
spec: # pod template spec
  hostNetwork: true
  containers:
    - name: app
      image: ghcr.io/acme/app:latest
      securityContext: { privileged: true }
```

**Do:**
```yaml
spec: # pod template spec
  automountServiceAccountToken: false
  securityContext: { runAsNonRoot: true, seccompProfile: { type: RuntimeDefault } }
  containers:
    - name: app
      image: ghcr.io/acme/app@sha256:<digest>
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true # mount an emptyDir volume on each path the process must write (/tmp)
        capabilities: { drop: ["ALL"] }
      resources: { limits: { cpu: 500m, memory: 256Mi } }
```

**Verify:** `kubectl label --dry-run=server --overwrite ns <namespace> pod-security.kubernetes.io/enforce=restricted` returns no violation warning; `kubectl get pod <pod> -o jsonpath='{.spec.automountServiceAccountToken} {.spec.containers[*].securityContext.readOnlyRootFilesystem} {.spec.containers[*].resources.limits}'` prints `false`, then `true` and a CPU and memory limit for every container; and `kubectl get networkpolicy -n <namespace>` lists a default-deny policy (empty `podSelector`, `Ingress` and `Egress` in `policyTypes`).

### INF-14 — Audit trails and environment separation
[A09:2025 · ASVS V16.4 · SSDF PO.5]

**Rule:** Give each environment (development, staging, production) its own account or project, network, state backend, secrets and deploy identity, so no credential issued for one is accepted in another, and gate production deploys behind a protected environment with required review. Record every control-plane, IAM and pipeline action in an encrypted, integrity-validated audit trail stored outside the environment it audits, where workload and deploy roles cannot alter or delete it.

**Avoid:**
```hcl
resource "aws_cloudtrail" "audit" {
  name           = "audit"
  s3_bucket_name = aws_s3_bucket.app.id # same account as the workloads, which can delete it
}
```

**Do:**
```hcl
resource "aws_cloudtrail" "audit" {
  name                       = "audit"
  s3_bucket_name             = var.log_archive_bucket # owned by a separate log-archive account
  is_multi_region_trail      = true
  enable_log_file_validation = true
  kms_key_id                 = var.log_archive_kms_key_arn
}
```

**Verify:** `aws cloudtrail get-trail-status --name audit` shows `IsLogging: true` and `aws cloudtrail validate-logs --trail-arn <arn> --start-time <time>` reports valid digests; the staging deploy role gets `AccessDenied` on every production resource and on the log bucket; `gh api repos/<owner>/<repo>/environments/production --jq '.protection_rules[].type'` lists `required_reviewers`.

### INF-15 — Runtime secret delivery to workloads
[A02:2025 · ASVS V13.3 · CWE-200]

**Rule:** Deliver runtime secrets to a pod, task or function from a secrets manager when it starts: through the platform's secret-store integration (an operator or CSI driver that syncs or mounts the secret), a mounted secret object, or a fetch made with the workload's own identity. Never write them as literal values in manifests, chart values, task definitions, image `ENV` or IaC variables with defaults. Prefer a read-only file mount to environment variables, which every child process inherits; encrypt the cluster's secret storage at rest; and let only the one workload identity that needs a secret read it (INF-06).

**Avoid:**
```yaml
spec: # pod template spec
  containers:
    - name: app
      env:
        - { name: DB_PASSWORD, value: "<real-password>" } # literal in a committed manifest
```

**Do:**
```yaml
spec: # pod template spec
  containers:
    - name: app
      volumeMounts:
        - { name: db-credentials, mountPath: /run/secrets/db, readOnly: true }
  volumes:
    - name: db-credentials
      secret: { secretName: app-db } # synced from the secrets manager by the cluster's operator or CSI driver, never committed
```

**Verify:** `kubectl get pod <pod> -o jsonpath='{.spec.containers[*].env[*].value}'` prints no secret value; a secret scanner (gitleaks, trufflehog) over manifests, chart values and task definitions reports no finding; rotating the secret in the store reaches the workload without a commit or an image rebuild.

### INF-16 — Runner and cache trust boundaries
[A03:2025 · A08:2025 · SSDF PO.5]

**Rule:** Run code from untrusted contributors (fork pull requests, externally triggered jobs) only on ephemeral, isolated runners that are created for one job and destroyed after it, with no long-lived credentials on the machine and no network path to internal systems. Never attach a persistent self-hosted runner to a public repository or to any pipeline that outside contributors can trigger. Treat build caches as untrusted input: a cache that an untrusted build can write (runner disk, remote build cache, registry layer cache, CI cache on a privileged trigger) is never restored by a release or deploy job, which starts clean or reads only caches written by trusted branch builds.

**Avoid:**
```yaml
jobs:
  build: # one job for pull requests and releases, on a public repository
    runs-on: [self-hosted, linux] # persistent machine: files and tool caches left by a fork PR reach the release
    steps:
      - run: npm ci && npm run build
```

**Do:**
```yaml
jobs:
  test: # runs fork code
    runs-on: ubuntu-latest # hosted runner: a fresh VM per job, destroyed afterwards
    steps:
      - run: npm ci && npm test
  release:
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest # self-hosted only if ephemeral (one job per instance) and unreachable from fork PRs
    cache-mode: none # restores no cache (github.com workflow key; elsewhere keep cache steps out of release jobs)
    steps:
      - run: npm ci && npm run build
```

**Verify:** `zizmor --pedantic .` reports no `self-hosted-runner` or `cache-poisoning` finding; `gh api repos/<owner>/<repo>/actions/runners --jq .total_count` prints `0` for a public repository, and elsewhere `--jq '.runners[] | select(.ephemeral != true) | .name'` prints nothing; the release job log shows no cache restore.

### INF-17 — Recoverability of stateful resources
[SSDF PW.9]

**Rule:** Give every stateful resource (database, bucket, volume, durable queue) automated backups or versioning with a retention period that meets the recovery objective, kept where the workload role cannot delete them, plus deletion protection and a final snapshot on destroy. Test a restore on a schedule: an untested backup is not a control. Apply infrastructure changes to production only from a saved plan that a second person has reviewed for destroy and replace actions, never from an unreviewed auto-approved apply.

**Avoid:**
```hcl
resource "aws_db_instance" "main" {
  backup_retention_period = 0    # no automated backups
  skip_final_snapshot     = true # destroy leaves nothing to restore
}
# changed from a laptop with: terraform apply -auto-approve
```

**Do:**
```hcl
resource "aws_db_instance" "main" {
  backup_retention_period   = 14
  deletion_protection       = true
  final_snapshot_identifier = "main-final" # skip_final_snapshot stays false
  lifecycle { prevent_destroy = true }
}
resource "aws_s3_bucket_versioning" "uploads" {
  bucket = aws_s3_bucket.uploads.id
  versioning_configuration { status = "Enabled" }
}
# pipeline: terraform plan -out=tfplan, a reviewer approves the output of terraform show tfplan, then terraform apply tfplan
```

**Verify:** `aws rds describe-db-instances --query 'DBInstances[].[DeletionProtection,BackupRetentionPeriod]'` shows `true` and the agreed number of days for every instance; `aws s3api get-bucket-versioning --bucket <bucket>` returns `"Status": "Enabled"`; a restore into a scratch environment succeeded within the agreed interval; production changes come only from a reviewed plan file.
