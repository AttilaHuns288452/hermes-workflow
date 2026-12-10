# MAICA backend integration (MAS submod stack)

## Architecture

- MAS 0.12.20 Deluxe + MAICA ChatSubmod (frontend) + native `mi_maica` backend
  in its own venv.
- Backend runs as a user service (`maica-backend`): WebSocket `:5000`, HTTP
  `:6000`. Health: `curl http://127.0.0.1:6000/accessibility` →
  `{"content":"serving","success":true}`.
- The frontend's slot for the local backend is provider **9999**; slot 0 is the
  web catalog's local entry and is rejected by the availability check.
- Logs: game `log/submod_log.log` (`maica_talking returned …`, request timeouts),
  backend `journalctl --user -u maica-backend`.

## Patch discipline for the backend

The service imports **installed site-packages**, not the repo source tree.

- Patch both `~/Documents/Projects/maica-backend/mi_maica-<ver>/maica/...` and
  `.venv/lib/python3.12/site-packages/maica/...`; a source-only fix passes tests
  while the service keeps running old code.
- After any backend module change, restart the user service to load it. Confirm
  no in-flight chat first, then `systemctl --user restart maica-backend` and
  verify `/accessibility` plus a clean journal tail. A green pytest run is not
  activation.
- Keep every local patch listed in the project's `MAICA-BACKEND.md`; a reinstall
  reverts them. Re-apply the list after any upgrade.

## Loopback image URLs fail at a remote vision provider

Symptom: image upload succeeds, then `maica_talking returned disconnected`; the
backend journal shows a provider 400 such as
`Failed to download image from http://127.0.0.1:6000/vista?content=<uuid>`,
followed by the frontend's 300 s request timeout.

Cause: the frontend hands the remote provider a loopback `/vista` URL. The
provider cannot reach `127.0.0.1` or private ranges.

Fix at the request boundary, before every upstream `responses.create`: detect
loopback/private `/vista` URLs, read the bytes from the backend's own image
store, and inline them as `data:image/<mime>;base64,...`. Leave remote URLs
untouched. This covers native MVista, dedicated Vista and MPostal in one place.
Verify with a synthetic image through the live provider and assert the expected
answer (e.g. colour), not just HTTP 200.

General rule: a local service passing image URLs to a remote multimodal API must
inline loopback/private URLs at the boundary; the remote side can never fetch
them.

## Verification order

1. Focused backend tests plus the broader suite.
2. Restart the service; check `/accessibility` and journal for errors.
3. One live text WebSocket query returns READY and releases the chat lock.
4. One live vision request with a synthetic image returns the expected result.
5. Confirm the game-side thumbnail path stays relative
   (`Submods/MAICA_ChatSubmod/vista_cache/...`) — absolute paths are unloadable
   by Ren'Py 6.99.
