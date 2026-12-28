# ΦHomeConstruct — Office Bridge C01 · v0.1.0 candidate

**PHI369 Labs | OFFLINE_CANDIDATE | Authority NONE**

This is a standalone capability preview, not a second Home, a repository deployment, an installed ΦMadaPrime instance or a native Vessie activation. Open `PhiHomeConstruct.html` in a current desktop browser. No server or model provider is required.

## First session

1. The initial Office program is **From Construct to Office**. Load it, make the branch decisions, and attempt transfer.
2. Select a Home surface and choose **Open surface**. The Garage loads the patch room, Parallax loads the reachability program, Forge opens the shared Workbench and Think Tank opens the witness allocation experiment. The Memory Scroll Chamber opens the local program list for manual checkpoint save/import; it does not contact TMC.
3. While viewing a program, workspace or experiment, choose an Office review destination and **Stage review**. Review the snapshot and explicitly export the packet. Stage does not transmit, pay, schedule, or mutate any native system.
4. On the same or another offline instance, choose **Inspect packet** and select the exported JSON. Review the unverified summary. Export the raw checkpoint and use the original Construct Import control to resume if wanted.
5. Save individual original sessions/workspaces before exiting. Nothing is automatically retained across browser tabs or closes.

All eight preview surfaces use one in-memory Construct controller. Office is a **provisional surface alias in existing Room 05**, not a new room; native placement remains an owner decision. The four desk destinations are conceptual review routes based on existing ΦMadaPrime features; they are not real desk IDs, model assignments, worktree handles or inboxes.

## Architecture boundary

- Infinite Home owns spatial navigation and access.
- ΦMadaPrime owns real desks, review workflow, and any future approved task allocation.
- ΦConstruct owns inert program, session, workbench, and source-map operations.
- Vessie owns approved execution routing. ΦTrust, ΦStream and TMC remain existing bounded services, not opened here.
- C01 connects only UI context and a manually exported record. No IPC, external navigation, file broker, provider start, state API, ANC award, native lock, Git operation, or registry write.

The original offline console is copied unchanged to `src/PhiConstruct.base.html`. Rebuild to a fresh path with `python build.py src/PhiConstruct.base.html another.html`. The resulting standalone HTML plus source, tests and checksums are included. Offline files are not a cryptographic proof of provenance, origin independence, successful practice, or human identity.

## Review contract

`phi.home.construct.review/1` uses exactly:
- `schema`: literal format above.
- `authority`: literal `NONE`.
- `classification`: literal `UNVERIFIED_LOCAL_REVIEW`.
- `surface_id`, `room_id`: allowed pair from src/registry.json. Indicates the selected review context, **not chronological provenance** of every branch.
- `desk_id`: a declared preview route.
- `payload`: original intact `phi.session/1` or `phi.work/1`. Lab output is a synthetic `phi.work/1` calculation.

Maximum 256 KiB, UTF-8 JSON; strict parsed top-level field set, room/desk IDs, authority, and original core payload validation. The browser uses JSON.parse (duplicate keys resolve to the last occurrence); never treat it as authenticated. No signature, certificate or approval. All display fields are inert and rendered as text. No automatic native import. The original Workbench can separately export `phi.evidence/1` source maps; C01 does not wrap or independently verify them. Clarify affirmative propositions and comparable scopes before interpreting source maps. No automatic promotion of training into real work.

## Checks and status

See receipts/CHECKS.txt and receipts/requirements.md. JavaScript controller tests use in-memory element stand-ins, not a real browser. The Chromium launch failed in the build environment because the browser binary was absent. The included optional Playwright test should be run on a machine with a working browser; set PHI_CHROMIUM to an executable if needed. The Office bridge has not been validated on Windows WebView2 or on the live H-series. No independent release verification.

## Next action

Read RELAY-HANDOFF.md. Stage outside the active H-series, verify the candidate and run a passive, owner-approved read-only preview after Relay's current native gate permits it. Preserve the original Home and ΦConstruct. This directory is an additive research-to-practice candidate; it does not supersede the E0a protocol or its integrity manifest.
