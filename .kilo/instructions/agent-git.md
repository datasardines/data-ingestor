# Agent Git Identity

Before committing, pushing, or opening a pull request, configure the GitHub App identity in the current shell:

```bash
source scripts/agent-git-setup.sh
```

Then use `git commit`, `agent_push`, and `agent_pr` as documented in [workflows/git/workflow.md](../../workflows/git/workflow.md#agent-publishing-identity). Never push directly to `main`, and never approve or merge your own pull request.
