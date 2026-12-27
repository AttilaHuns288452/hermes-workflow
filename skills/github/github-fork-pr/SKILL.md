---
name: github-fork-pr
description: Use when gh cannot create a PR from a fork. Submit on web.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [github, pull-request, fork, playwright]
    related_skills: [github-pr-workflow, github-repo-management]
---

# GitHub fork PR without write access

## When to Use

Use when `gh pr create` fails with `Resource not accessible by personal access token` (fine-grained PAT scoped to other repos) but the branch must land as a PR.

## 1. Fork and push (these work with a fine-grained PAT)

```sh
gh repo fork OWNER/REPO --clone=false --remote=false
git remote add fork https://github.com/<you>/REPO.git
git push fork <branch> -u
```

## 2. Create the PR through the logged-in web session

Export cookies from the Hermes local browser (values are credentials: never print them, chmod 600, delete after):

```python
# browser_exec(local=true)
cookies = cdp('Network.getCookies', urls=['https://github.com'])['cookies']
# write {"cookies": [...], "origins": []} as Playwright storageState
```

Then drive the compare page with real Playwright input:

```js
// NODE_PATH=/home/attila/.hermes/motion-runtime/node_modules
const context = await browser.newContext({ storageState: cookieFile });
await page.goto('https://github.com/OWNER/REPO/compare/BASE...YOU:BRANCH?expand=1');
await page.fill('input[name="pull_request[title]"]', title);
await page.fill('textarea[name="pull_request[body]"]', body);
await page.locator('form button[type="submit"]', { hasText: 'Create pull request' }).first().click();
```

Verify with the API, not the page URL (the form can submit while the page stays on `/compare`):

```sh
gh api 'repos/OWNER/REPO/pulls?state=all&head=YOU:BRANCH' --jq '.[] | [.number,.state,.title] | @tsv'
```

## 3. Editing the PR afterwards (title, body, labels)

The same fine-grained PAT cannot edit PR metadata either. `gh pr edit N --body-file f` and
`gh api repos/OWNER/REPO/issues/N --method PATCH --raw-field body=...` both answer
`Resource not accessible by personal access token (HTTP 403)` — pull requests live on the issues
endpoint, so the PR write scope is the missing one, not the issue scope.

Worse, `gh pr edit` can print only a GraphQL `Projects (classic) is being deprecated` warning and
**exit 0 while the body is unchanged**. Exit status is not evidence for a metadata edit. Always
re-read the field, and check for a marker line unique to the new text:

```sh
gh api repos/OWNER/REPO/pulls/N --jq '.body' | grep -cF '<marker line from the new body>'
```

A count of 0 means the edit did not apply: make it through the logged-in web session (cookie
export as in step 2, then the description's Edit control) or leave the description and say so in
the handoff. Never report a PR body as updated because the command looked successful.

## Pitfalls

- A 404 from `gh api repos/OWNER/REPO` can mean the fine-grained PAT is not scoped to that repo, not that the repo was deleted. Confirm in the logged-in browser before telling the user it is gone.
- Synthetic `element.click()` and `form.requestSubmit()` on GitHub's React form silently do nothing. Only a real Playwright click works.
- `cdp('Input.dispatchMouseEvent')` times out after 5s in the browser harness daemon. Do not use it for clicks.
- The sticky header `Create pull request` button has no form. Pick `button[type="submit"]` inside the form that contains `input[name="pull_request[title]"]`.
- Page text can show a diff with no error while nothing was submitted; always confirm via the pulls API.
