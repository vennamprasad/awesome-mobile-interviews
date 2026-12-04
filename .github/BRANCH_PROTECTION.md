# Branch Protection and Required Checks

The `main` branch should require pull requests and passing CI before merge.

## Recommended Settings

- Require a pull request before merging.
- Require at least one approval.
- Dismiss stale approvals after new commits.
- Require review from code owners when CODEOWNERS is present.
- Require conversation resolution before merging.
- Require status checks to pass before merging.
- Require branches to be up to date before merging.
- Restrict force pushes.
- Restrict branch deletion.
- Do not allow merges when CI is failing.

## Required Workflow Checks

The `validate_resources.yml` workflow should expose these required checks:

- `Verify Live Repositories & Star Badges`
- `Validate Local Markdown Links`
- `Validate Company Guide Metadata`
- `Validate README Navigation Coverage`
- `Check Mermaid Block Headers`
- `Report Near-Duplicate Content`
- `Validate Company Directories`
- `Validate Search Index`
- `Validate Documentation Snippet Inventory`
- `Validate Freshness Dashboard`
- `Test Markdown Link Validator`

GitHub status check names are based on the workflow and step/job names; confirm exact names after the workflow is installed on `main`.

## Merge Rules

- Documentation-only pull requests still run Markdown and unit validation.
- Company interview changes require NDA/confidentiality review.
- Company-folder or migration changes require local-link and count validation.
- External-link findings are advisory until the same URL is confirmed stale on a second check.
