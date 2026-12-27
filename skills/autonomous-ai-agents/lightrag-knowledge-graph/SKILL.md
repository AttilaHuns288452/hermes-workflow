---
name: lightrag-knowledge-graph
description: Query the local skill knowledge graph semantically.
---

# LightRAG Knowledge Graph

Local LightRAG (HKUDS) server that indexes every `SKILL.md` into an entity/relation
graph. Use it for **semantic, cross-skill** questions. For exact name lookup use
`lightrag_find.py` (BM25, instant); for reading a specific skill use `skill_view`.

## What it is not (state this before considering any consolidation)

The graph is DERIVED from the skills, not a container holding them. Deleting a
skill directory empties its next chunk; `index-skills` has nothing to read. Skills
remain the source of truth and LightRAG remains a rebuildable cache.

It also cannot replace a skill load, for four structural reasons:

- `ask` returns synthesized prose, not a file. The body, ordering, exact commands,
  and `linked_files` (scripts/, templates/, references/) never come back through it.
- Chunks are `fixed_token` slices, so tables, step order, and verbatim commands get
  cut and reflowed. A skill's value is that the procedure arrives INTACT.
- The index is refreshed nightly, so it lags disk by up to a day.
- It is the expensive path (LLM extraction + synthesis). Its own routing rule is to
  call it only when the BM25 path list cannot answer.

So "LightRAG exists in this harness, therefore skills are redundant" is false in
both directions: it cannot serve a skill body, and it cannot serve the prompt
catalog either. Reducing the ~20 tok/row catalog is a ROW-COUNT problem (see
`workflow/token-saver`), and LightRAG does not buy any of it back — you still load
the skill after the lookup, so it adds a hop rather than replacing one.

The genuine niche: a question spanning MANY skills where no keyword matches, e.g.
"which of my skills touch money precision, and do any conflict?". `skills_list` is
name+description only and cannot answer that; nothing else can either.

## Service

| | |
|---|---|
| URL | `http://127.0.0.1:9621` |
| API key | `lr_local_hermes_9621` (header `X-API-Key`) |
| Unit | `systemctl --user status/restart lightrag.service` |
| WebUI | `http://127.0.0.1:9621/webui` |
| Data | `~/.hermes/lightrag_db/` (JsonKV + NanoVectorDB + NetworkX) |
| Repo | `~/Documents/Projects/lightrag` (venv `.venv`, v1.5.8) |
| LLM | configured LightRAG extraction model; inspect the running service/config for the live route |
| Embedding | local Ollama `nomic-embed-text` (768d) |

## CLI

```bash
python3 ~/.hermes/scripts/lightrag_hermes.py status
python3 ~/.hermes/scripts/lightrag_hermes.py ask "question" [--mode mix|local|global|hybrid|naive]
python3 ~/.hermes/scripts/lightrag_hermes.py index-skills          # incremental sync
python3 ~/.hermes/scripts/lightrag_hermes.py index-skills --reset  # rebuild
python3 ~/.hermes/scripts/lightrag_hermes.py index-skills --with-references   # +2,751 files, hours
python3 ~/.hermes/scripts/lightrag_hermes.py graph "CONCEPT"
```

Reindex in the background (survives the agent's memory cgroup):

```bash
systemd-run --user --collect --unit=lightrag-index --setenv=PYTHONPATH= \
  bash -lc '~/Documents/Projects/lightrag/.venv/bin/python ~/.hermes/scripts/lightrag_hermes.py index-skills'
journalctl --user -u lightrag-index -f
```

Query modes: `local` (entity-centric), `global` (theme/relation-centric), `hybrid`,
`naive` (plain vector), `mix` (default, graph + vector).

## Raw API

```bash
curl -s -H 'X-API-Key: lr_local_hermes_9621' -H 'Content-Type: application/json' \
  -d '{"query":"...","mode":"mix"}' http://127.0.0.1:9621/query

curl -s -X POST -H 'X-API-Key: lr_local_hermes_9621' -H 'Content-Type: application/json' \
  -d '{"text":"...","file_source":"mydoc.md"}' http://127.0.0.1:9621/documents/text

curl -s -H 'X-API-Key: lr_local_hermes_9621' http://127.0.0.1:9621/documents/pipeline_status
# delete by id: the method is DELETE, not POST (POST returns 405)
curl -s -X DELETE -H 'X-API-Key: lr_local_hermes_9621' -H 'Content-Type: application/json' \
  -d '{"doc_ids":["doc-..."]}' http://127.0.0.1:9621/documents/delete_document
```

## Pitfalls

- **`file_source` is reduced to a basename** and is the document identity. Two
  files both called `SKILL.md` collapse into one doc. Always send unique flat
  names (`skills__decide.md`). `/` and `:` are rejected outright.
- **Never index archived or vendored trees.** `~/.hermes/skills/.archive/**` holds
  retired copies of skills that still exist live, so every archived file collides
  with its live twin and lands as `failed` with `Identical content already exists
  under another filename. Original doc_id: …`. Those failures are permanent —
  reprocessing cannot fix them. Filter them in the collector
  (`if ".archive" in path.parts or "node_modules" in path.parts: continue`),
  and delete any already-indexed ones (see *Keeping the corpus honest*).
- **`indexed_files.json` stamps outlive their documents.** The incremental sync
  skips a source whose `size:mtime` stamp matches, so after any delete the skill
  stays invisible forever: the stamp says "unchanged", the document is gone, and
  `index-skills` reports `0 new/changed` while the graph is missing it. Never
  trust a skip decision without also diffing the stamp keys against the live
  document list (see *Keeping the corpus honest*).
- **`PYTHONPATH` must be empty** when starting the server. This shell exports a
  Python 3.14 site-packages dir that shadows the venv's pydantic and crashes
  startup with `ImportError: cannot import name 'ArgsKwargs'`. The systemd unit
  sets `Environment=PYTHONPATH=`.
- **Chunking payload**: `{"strategy":"fixed_token","params":{"chunk_token_size":900,
  "chunk_overlap_token_size":100}}`. Wrong keys → HTTP 422 at request parse time.
- **Embeddings are local-only.** No provider in `config.yaml` serves
  `/v1/embeddings` (xKiro/stdcmpt/commandcode all 404). Do not try to point
  `EMBEDDING_BINDING_HOST` at a chat gateway.
- **Delete/clear is serialized and silently partial.** `DELETE /documents/delete_document`
  with `{"doc_ids": [...]}` answers `{"status":"deletion_started"}` or
  `{"status":"busy"}`. A `busy` reply still consumes the request but deletes only
  part of the batch (observed: 10 ids requested, 1-2 removed), so a big batch loop
  looks like progress while the count barely moves. Wait for
  `/health` → `pipeline_busy: false` before each round, delete **3 ids per round**,
  sleep ~30s, and re-scan for remaining ids rather than assuming the batch landed.
- **The LLM binding must match the live provider, and the relay may need a header.**
  Extraction uses whatever `.env` names (`LLM_BINDING_HOST`, `LLM_MODEL`,
  `LLM_BINDING_API_KEY`); update all three and restart when the provider changes.
  For the opencode-go relay (`https://opencode.ai/zen/go/v1`) every request needs
  an `x-opencode-session` header, which the OpenAI client built in
  `lightrag/llm/openai.py` does not send: add a small `OPENCODE_SESSION_HEADER`
  env hook to its `default_headers` (session-less calls 400/502), then restart.
  Death signature: `/query` returns HTTP 200 `No relevant context found` while
  `server.log` shows the provider's 4xx (`insufficient credits`) — the server
  masks provider failure as an empty result.
- **`rglob("SKILL.md")` skips symlinked skills.** Skills linked in from
  `~/.claude/skills` resolve in the catalog but never reach LightRAG, so the graph
  silently indexes fewer docs than the live tree (562 of 574 measured). Collect
  with `os.walk(root, followlinks=True)` and prune `.archive`/`node_modules`/`.git`
  via `dirnames`; then assert the indexed document count equals the live count.
- **Rerank defaults on with no model configured.** Every query logs `Rerank is
  enabled but no rerank model is configured` and silently skips it, which masks
  real warnings. Send `enable_rerank: false` in the client's `/query` payload (or
  configure a rerank model).
- **The BM25 companion index has two independent failure modes.** In
  `lightrag_build_index.py`, the hand-rolled frontmatter parser must stop
  collecting description continuation lines at the first non-indented YAML key:
  appending every indented line glues `hermes:`/`commands:`/`metadata:` into the
  indexed description (hundreds of docs). And because `lightrag_find.load_index()`
  keys documents by name, mirror copies silently overwrite local ones: dedupe at
  build time with local roots scanned first, then assert
  `N == len(docs) == len(unique names)`.
- **A quota wall mid-run leaves documents `failed`.** Fix with
  `POST /documents/reprocess_failed` (one retry per failed doc per request), or
  `python3 ~/.hermes/scripts/lightrag_retry_failed.py`, which re-derives each
  file from its `file_source` and resubmits it. Both eventually reach
  `failed: 0`.
- **Incremental replacement: the 409 recovery path has three traps.** A 409 whose body says the
  source already exists is a document-identity conflict, not pipeline backpressure.
  (a) `DELETE /documents/delete_document` takes the DELETE method with `{"doc_ids": [...]}`; a POST
  returns **405**, so a handler written with the shared POST helper silently fails forever.
  (b) `POST /documents/paginated` answers `{"detail":"API Key required"}` even with `X-API-Key`, and
  the old lookup fetched only page 1 of 567 docs, so it could never resolve a source outside the
  first page. Resolve source to doc id from the local
  `~/.hermes/lightrag_db/kv_store_doc_status.json` (`file_path` field) instead; it is complete and
  authoritative.
  (c) The server can return **409 while still enqueuing the rest of the batch**. Re-POSTing the whole
  batch then re-conflicts with the docs it just accepted.  Pre-delete any source already present in
  doc status, wait for the deletion, then POST; on 409 verify every source now exists before
  accepting the batch, and let the next run reconcile anything genuinely missing.
  When `index-skills` still exits `LightRAG rejected batch after retries: [...]`, the stamps
  from every earlier successful batch are already saved, so the next run's
  `corpus: N new/changed` is exactly the failed batch: just re-run it in the background. The
  retry's own stale-delete step clears the leftover `dup-...` failed records for those sources
  before posting, so do not hand-delete them. Verify a source landed by reading
  `kv_store_doc_status.json` (`status: processed`, `file_path` = source name) rather than
  trusting `state` stamps, which can be old.
  `wait_idle` must check `destructive_busy` as well as `busy`, or it returns while a delete is still
  running. Do not call a busy pipeline "stuck" from a 60-second sample: check `job_name` and
  `latest_message` first, an 8-document extraction can legitimately run for many minutes.
- **Never run `index-skills` in the foreground under `timeout` (or piped through `tail`).** Three things go wrong:
  (a) killing the client does NOT stop server ingestion — the batch keeps processing and finishes, but the
  client never reaches `save_state`, so `indexed_files.json` keeps the old stamps and the next run sees the
  same docs as new/changed, deletes them and re-extracts (an LLM-paid repeat); (b) the only progress line
  (`corpus: N new/changed`) is block-buffered on a pipe, so a tailed/killed run prints nothing — use
  `python3 -u` when you must watch it; (c) an 8-doc extraction runs for many minutes even when `/health`
  is green. Launch it detached with the `systemd-run` recipe above and poll
  `python3 ~/.hermes/scripts/lightrag_hermes.py status` plus `/documents/pipeline_status` (`busy`,
  `job_name`, `latest_message`) instead. If a foreground run was killed mid-batch and the docs are already
  `processed` in `kv_store_doc_status.json`, either let the nightly `discovery_refresh.py` reconcile or
  write the three stamps by hand in the script's own format (key `skills__<cat>__<name>.md`, value
  `"<size>:<int(mtime)>"`, same as the live `SKILL.md` stat) so the next sync skips them.
- Server RSS settles around 1.3 GB for a 32k-node graph; storage on disk ≈650 MB
  (the LLM response cache is most of it — drop `ENABLE_LLM_CACHE` only if disk
  matters more than re-extraction speed).
- `pkill -f lightrag-server` kills the invoking shell too (pattern in its own
  argv). Use `pkill -f '[l]ightrag-server'` or `systemctl --user restart`.

## Cost

Extraction is the only spend, and it runs on whatever LLM binding `.env` names.
Embeddings are local via Ollama (nomic-embed-text, CPU). A dead provider turns
extraction into `failed` documents — fix the binding and reprocess before
rebuilding the corpus.

## Corpus coverage

The default corpus is the live `~/.hermes/skills` tree. Use `status` for the current document and processing counts. `--with-references` expands the corpus with `~/Documents/SkillReferences`; its size and runtime are live values, so check capacity and status before starting a large sync.

## Keeping the corpus honest

A single document per live skill directory is the invariant. Three things break it
— archived trees, deleted skills left behind as orphan docs, and stale
`indexed_files.json` stamps — and they fail in opposite directions (ghost docs vs
silently missing skills), so checking one number is never enough. Compare both sets:

```bash
python3 ~/.hermes/scripts/discovery_refresh.py            # sync + purge + reconcile, silent when clean
python3 ~/.hermes/scripts/discovery_refresh.py --selftest  # 3 assert-based checks
```

That script runs nightly (cron `d41d3840aec4`, 03:00) and does, in order:
`codegraph sync`/`init` → `lightrag_hermes.py index-skills` → purge archived and
orphaned docs → drop state stamps whose document is gone, then re-index. The last
step is the one people forget: purging documents without forgetting their stamps
leaves live skills unindexed and every later sync reports success.

Manual verification — both sides must match before you declare the graph healthy:

```bash
# documents, by status (GET)
curl -s -H 'X-API-Key: lr_local_hermes_9621' http://127.0.0.1:9621/documents/status_counts
# live skill dirs on disk
grep -rl . ~/.hermes/skills --include=SKILL.md | grep -vc '/.archive/'
```

The BM25 file is install-wide, not profile-local. `lightrag_find.py` resolves
`HERMES_HOME=~/.hermes/profiles/<name>` back to the parent install root, so
specialist profiles can use the same exact-name index without copying it into
every profile home.
```
