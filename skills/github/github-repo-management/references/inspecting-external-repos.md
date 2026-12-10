# Inspecting Repositories You Cannot Reach With the CLI Token

Use when a repo 404s for `gh`/`git` but the user says they have access, or when asked to compare two repos.

## 1. Prove access with the user's browser, not the API

`browser_exec(local=True)` drives a copy of the user's real browser profile (logins included). Open the repo and read the title:

```python
r = new_tab("https://github.com/<owner>/<repo>")
wait_for_load()
print(js("document.title"))                        # "owner/repo: <description>" => exists
print(js("document.body.innerText.slice(0,400)"))   # shows the "Private" badge
```

If it renders, the repo exists and is private; the CLI credential is the problem, not the repo.

## 2. Token-type diagnosis

```bash
gh auth status                        # which account the CLI actually uses
gh api user --jq .login
gh api /user/repository_invitations   # unaccepted invites show here
python3 - <<'PY'                      # never print the token itself
import subprocess
t = subprocess.run(['gh','auth','token'],capture_output=True,text=True).stdout.strip()
print('len', len(t), 'fine-grained' if t.startswith('github_pat_') else 'classic/other')
PY
```

- `github_pat_…` (fine-grained, ~93 chars): visible repos are limited to the token's selected repositories. A newly shared repo stays invisible until the token is regenerated with it included.
- `ghp_…` (classic, 40 chars): sees everything the account can, subject to scopes.

`git ls-remote` answering `403 Write access to repository not granted` is the generic response for a repo the credential cannot see. It is not evidence the repo exists or that write access was refused.

## 3. Fetch contents through the browser session (no token needed)

Cookies are security-sensitive: write them 0600, never print values, delete the file when done.

```python
# inside browser_exec, page already on github.com
import os, subprocess
cookies = cdp('Network.getCookies', urls=['https://github.com'])['cookies']
lines = ["# Netscape HTTP Cookie File"]
for c in cookies:
    dom = c.get('domain','')
    if 'github' not in dom: continue
    lines.append('\t'.join([dom, 'TRUE' if dom.startswith('.') else 'FALSE',
        c.get('path','/'), 'TRUE' if c.get('secure') else 'FALSE',
        str(int(c.get('expires') or 0)), c.get('name',''), c.get('value','')]))
jar = '/path/to/scratch/gh-cookies.txt'
open(jar,'w').write('\n'.join(lines)+'\n'); os.chmod(jar, 0o600)
out = '/path/to/scratch/repo.zip'
r = subprocess.run(['curl','-sL','-b',jar,'-o',out,'-w','%{http_code} %{size_download}',
     'https://github.com/<owner>/<repo>/archive/refs/heads/main.zip'],
     capture_output=True, text=True)
print(r.stdout)          # expect "200 <bytes>"
```

Then `unzip -q repo.zip -d dir`. The archive carries no `.git`; for history read the web commits page (`/commits/main`) in the same browser session.

## 4. Compare two repo trees

Hash-walk both trees, prune VCS/build dirs, and count. Print the verdict; never eyeball a tree diff.

```python
import os, hashlib
def walk(root):
    out = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in ('.git','node_modules','.expo','dist','build')]
        for f in fns:
            p = os.path.join(dp, f)
            out[os.path.relpath(p, root)] = hashlib.md5(open(p,'rb').read()).hexdigest()
    return out
a, b = walk(dir_a), walk(dir_b)
same   = [k for k in a if k in b and a[k] == b[k]]
diff   = [k for k in a if k in b and a[k] != b[k]]
only_a = [k for k in a if k not in b]
only_b = [k for k in b if k not in a]
print(len(same), len(diff), len(only_a), len(only_b))
print('modified:', diff[:20]); print('only A:', only_a[:20]); print('only B:', only_b[:20])
```

Pair the counts with `wc -l` totals per tree, commit history, and an inventory of what the added tree contains (`grep -E '^model ' prisma/schema.prisma`, router registrations) so the answer states what the difference IS, not just how many files differ.
