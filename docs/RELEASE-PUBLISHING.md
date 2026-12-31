# Publishing Nightjar releases to the public downloads repository

Nightjar source is public in `ebk1996/nightjar_os`. Customer-facing ISO and iBox files are published as GitHub Release assets in the separate public distribution repository `ebk1996/nightjar_os_downloads`.

The workflow is configured to use the explicit action input:

```yaml
token: ${{ secrets.NIGHTJAR_DOWNLOADS_TOKEN }}
```

The ordinary `GITHUB_TOKEN` from the private source repository cannot write releases to a different repository. A narrowly scoped fine-grained personal access token (or a dedicated GitHub App token) is required.

## One-time GitHub configuration

This step must be completed by a repository owner because the connected GitHub editing integration cannot create or write Actions secrets.

### 1. Create a fine-grained token

1. Open GitHub **Settings → Developer settings → Personal access tokens → Fine-grained tokens**.
2. Choose **Generate new token**.
3. Give it a descriptive name such as `Nightjar public release publisher`.
4. Set an expiration appropriate to your rotation policy.
5. Under **Repository access**, choose **Only select repositories** and select only `ebk1996/nightjar_os_downloads`.
6. Under **Repository permissions**, grant **Contents: Read and write**. Do not grant administration, Actions, secrets, or unrelated repository permissions.
7. Generate the token and copy it once. Do not paste it into a chat, issue, commit, workflow file, or .env file.

### 2. Store it as a source-repository secret

1. Open the [Nightjar Actions secrets settings](https://github.com/ebk1996/nightjar_os/settings/secrets/actions) (sign in with repository-owner access).
2. Under **Repository secrets**, choose **New repository secret**.
3. Set the name exactly to `NIGHTJAR_DOWNLOADS_TOKEN`.
5. Paste the token into the secret value field and save.

The secret belongs in the source repository's Actions secrets, not in the public downloads repository.

### 3. Verify the public destination

Confirm that [nightjar_os_downloads](https://github.com/ebk1996/nightjar_os_downloads) remains public. Its Releases page is the customer download destination. Do not upload private source code or credentials there.

### 4. Publish a versioned release

After the ISO build, iBox package, checksums, and required CI/security checks have passed:

1. Create and push a version tag such as `v0.1.0` on the approved Nightjar source commit.
2. The `Build Nightjar OS and publish downloads` workflow builds the ISO and iBox ZIP.
3. It writes `SHA256SUMS`, uploads a CI artifact, and—on a `v*` tag—creates a public release in `nightjar_os_downloads`.
4. Verify the release page contains the ISO, iBox ZIP, and checksum file.
5. Download the files from a clean session and run:

```bash
sha256sum --check SHA256SUMS
```

Do not activate customer download buttons until the public assets and checksum verification have been independently confirmed.

## What this token can do

The token can write release contents only in the selected public downloads repository. It does not need access to the private Nightjar source, other NOVA repositories, account administration, or repository secrets. Rotate it if it is exposed or no longer required.
