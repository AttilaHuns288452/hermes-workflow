# Vendor plugin evaluation

Use this when a third-party project claims to improve Hermes, context handling, tool execution, or prompt efficiency.

## Procedure

1. **Define the claimed bottleneck before installing.** Separate fixed prompt cost, MCP schema cost, tool-result cost, conversation-history cost, latency, and reliability. Do not accept a generic "more context" claim as sufficient.
2. **Inspect the integration boundary.** Identify every hook, tool, middleware layer, subprocess, local port, storage backend, credential, and config mutation. Determine whether the feature is additive, overlapping, or replacing an existing Hermes capability.
3. **Trace the advertised path to a production caller.** A function definition, test, or registration is not evidence of runtime use. Follow the hook dispatch and call sites, then run the smallest real request that exercises the path.
4. **Check lifecycle and failure semantics.** Verify session scoping, lock bounds, restart persistence, fail-open behavior, marker round-trips, duplicate hooks, and whether a failed optimization preserves the original content.
5. **Audit local trust boundaries.** Require loopback and Host checks, authentication for state-changing management routes, no permissive CORS, bounded request bodies, workspace-safe file reads, SSRF-safe callbacks, and secret redaction. Treat an unset management token as an explicit risk, not as secure-by-default.
6. **Validate release integrity.** Pin matched components, inspect release checksums/signatures, and verify the binary-to-plugin version handshake. Do not install a moving branch or mismatched pair into the main runtime.
7. **Run an isolated A/B test.** Use a separate runtime home and provider route. Start with optional context-engine, auto-backgrounding, command rewriting, and proxy features disabled. Compare token counts, latency, tool correctness, retrieval fidelity, and failure recovery against the native Hermes path.
8. **Promote only on measured net benefit.** Keep the integration out of the main setup when it does not address the measured bottleneck or when its added credentials, processes, hooks, or failure modes outweigh the improvement.

## General pitfalls

- **Do not infer prompt savings from tool-result compression.** A plugin that replaces runtime output cannot reduce static system instructions, skill metadata, or MCP schemas unless it explicitly transforms those layers.
- **Do not call an overlapping context engine a replacement until its host methods actually mutate the message list.** A `compress()` method that returns the input unchanged, or a `should_compress()` method that always returns false, is a compatibility shell rather than an active engine.
- **Do not treat plugin validation or an MCP handshake as functional proof.** Registration proves loadability only; a real request and read-back are required to prove behavior.
- **Do not enable behavior-changing hooks during the first comparison.** Auto-backgrounding and command rewriting can change execution semantics, so isolate their effect from compression measurements.
- **Do not treat a local-only management route as harmless by default.** A hostile browser page is also a loopback client; require bearer authentication for writes and disable permissive CORS.
- **Do not treat a clean MCP handshake as a sandbox verdict.** For a tool that touches the local filesystem or spawns subprocesses, enumerate root-escape rejection, overwrite behavior, external program launches, client-supplied safety flags, and timeout bounds before registering it; then confine registration to the specialist profile that needs it, with an explicit workspace root and a tool allowlist.
- **Do not report a missing key, binary, or package as a product limitation.** Record the reproducible setup step or mark the test blocked; never convert setup state into a durable negative capability claim.

## Evidence standard

Report four separate verdicts: claimed capability, verified runtime behavior, security posture, and operational recommendation. Include exact versions and measured results, but do not install or modify the main runtime without explicit authorization.