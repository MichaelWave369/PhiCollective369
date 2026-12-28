# Relay · ΦHomeConstruct C01 handoff

**Owner request:** Explore ΦMadaPrime as the office within Infinite Home, and make the offline ΦConstruct capability reachable from the office and other existing rooms.

**Authority NONE.** This candidate is not an H-series launch packet, not a native readiness receipt, and not authorization to activate any provider, dispatch, TMC mapping, ANC payment, worktree or live room content.

1. When the active native test has finished, copy this candidate into a separate staging folder. Do not replace or write into any active installation. Verify SHA256SUMS before executing the candidate; compare the original base digest recorded below to the preserved copy. Treat imports as untrusted data.
2. Read README.md, src/registry.json, and receipts/requirements.md. Confirm the 36 canonical room IDs are unchanged and compare the proposed Office alias in room 05 with Mikey's actual intended Office location. If different, propose a mapping amendment; don't create a 37th room.
3. Run the portable controller checks with Node 18+:
   - `node tests/base_controller.js src/PhiConstruct.base.html`
   - `node tests/bridge_controller.js PhiHomeConstruct.html`
   For optional actual browser testing, use a working Playwright Chromium installation and `python tests/browser_test.py`. Alternatively, manually open the offline HTML, complete the office cartridge, enter Parallax, answer a branch, navigate Forge and back, stage a review, export it, inspect it, and extract the raw checkpoint. Confirm a forged authority field and mismatched room ID are rejected. Keep the original files intact.
4. If the owner approves a native display-only pilot later, propose the smallest inert binding via the existing Home room-capability registry and local app broker. Pin its capability/source digests, approval class, allowed room IDs and null endpoint. Prefer a single shared runtime/controller rather than one per room. The UI must not advertise permissions; enforce the real gate outside the renderer. In the native host, do not enable host-object access, arbitrary IPC, local file read/write or external web navigation for this preview. If the host cannot support the inert page without broadening authority, stop.
5. Deliver a separate validation receipt with hashes, explicit observed behavior, rejected fixtures, runtime state, network/provider/ANC effects (expected none), and a rollback plan. Independent Wayne review is requested only when scoped and authorized. Do not conflate a local practice record with native execution evidence. No changes to active native testing, blocked milestones, Classic or Vessie release gates.

Human release authority: project owner. Candidate prepared by Forge; no independent verification or release claimed.
1dafd3ffa0bab61c4b31de40e94a25ac5d049dd9fb1bae29a45555b56c17c471  src/PhiConstruct.base.html
