# Auditing a large in-tree skill library (thousands of SKILL.md in one repo)

Use when a repo ships its own catalog (an index JSON plus a `skills/` tree) and the question is bulk import versus cherry-pick. A link-index audit does not apply: there are real bodies to read. These are the steps, in order, and the numbers that make a rejection defensible.

## 1. Measure scale, exact collisions, and catalog tax

```bash
# shallow copy of catalog + skills tree only
git clone --depth 1 --filter=blob:none --sparse https://github.com/<owner>/<repo> /tmp/lib
cd /tmp/lib && git sparse-checkout set skills <path-to-index.json>
```

Collect installed names from every skill root (`~/.hermes/skills/` + every `skills.external_dirs`): frontmatter `name:` is the primary key, directory basename is the secondary one the resolver uses. Then compute:

- **name-to-name exact collisions** = `len(set(candidate_names) & installed_names)`
- **candidate-name vs installed-dir-basename collisions**
- **catalog tax** = `sum(len(n) + 1 for n in candidate_names) / 4` tokens per turn (names-only catalog mode). A 19-char name is ~5 tokens per turn; multiply by the pack size before saying "big".
- **vendor share** from index descriptions: count matches for MCP / Composio / Rube / hosted / API key / CLI (and inspect a sample of bodies for third-party npm/pip dependencies).

Any exact collision must be renamed or skipped before a bulk import: Hermes resolves by declared name, directory name, and path, and an ambiguous same-tier name makes `skill_view` refuse it.

## 2. Sample actual bodies, not index descriptions

Draw a random sample (100-200 entries, not the first N; index order is alphabetical) and fetch each SKILL.md concurrently. Record:

- valid frontmatter (`name` + `description` parse) rate
- median raw size in chars
- median count of H2/H3 sections
- share containing fenced code blocks
- share referencing extra `references/`, `scripts/`, or `assets/` files
- count of entries that mention a hosted service, API key, or MCP tool

A sample with 100% valid frontmatter, several-KB median bodies, and code in most files is real documentation. A pack with missing frontmatter or tiny bodies is a stub farm. Report the sample numbers beside the verdict.

## 3. Description-level overlap (not name-token overlap)

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

vec = TfidfVectorizer(stop_words="english", sublinear_tf=True)
X = vec.fit_transform([*installed_descs, *candidate_descs])
S = cosine_similarity(X[len(installed_descs):], X[:len(installed_descs)])
maxsim = S.max(axis=1)
```

Report median max-sim and the shares at >= 0.55, >= 0.45, >= 0.35. Near-0.55 entries are lexical duplicates; a median around 0.2 means most of the pack is not describing anything we already have. Name-token overlap (the share of words shared between names) is not a redundancy metric: every skill in a domain reuses the same nouns (`trading`, `security`, `nextjs`).

## 4. Read the repo's own risk taxonomy before counting labels

Index entries often carry `risk: safe | critical | offensive | unknown`. The meaning is repo-specific and usually stated in the README or quality bar. Typical definitions: `safe` = read-only, `critical` = modifies state (deletes files, pushes to prod), `offensive` = pentest/red-team. Do not translate `critical` into "unsafe" or "malicious"; check bodies for actual scan flags (network calls, credential reads, install commands) instead, and say which files you sampled.

## 5. Verdict and cherry-pick

Reasons that survive a deep check and can justify rejecting bulk import: exact name collisions, names-only catalog token tax, vendor/MCP-locked share with a runtime dependency you would need to install, mixed or unclear licenses, and overlap on the specific capability you already have.

Reasons that do not survive on their own: a high `critical` label share, name-token overlap, and "the index has N entries" (large size is not a redundancy finding).

After a bulk reject, grep candidate bodies for the concrete missing rules against the installed domain skill's body. For each hit that fills a real gap: install as its own class-level skill under the matching category, add `triggers:` covering the vocabulary, add a provenance line pinned to the source repo commit and the upstream LICENSE when present, write a one-line pointer in the domain skill already loaded for that work, and run the standard validation gate (frontmatter, collisions, health, mirror sync, index rebuild, discovery probes).
