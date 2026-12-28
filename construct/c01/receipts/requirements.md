# Scope freeze and build register

Controlling intent: The project owner accepted the prior conversational proposal for a reversible offline integration of ΦMadaPrime Office and shared ΦConstruct in Infinite Home. The earlier Home architecture directive preserves existing 36 room IDs and represents repositories as capabilities, rooms as contextual views and approvals separately from UI. Sources consulted: the Home architecture directive, native/repository convergence notes, ΦMadaPrime README, installed ΦConstruct contracts and original console. This is a bounded C01 candidate, no native changes.

| ID | Requirement | Implementation | Status / check |
|---|---|---|---|
| C01-01 | Preserve original console and Home gates | Exact base copy; isolated output; no native write | Implemented; compare SHA256SUMS |
| C01-02 | Shared capability across existing rooms | One sessions/workbench controller, 8 surfaces on 7 IDs | Controller executed using DOM stand-ins; real browser deferred |
| C01-03 | Office training | New office-handoff-v1 cartridge, three branches and transfer | Core shape checked; complete path replayed; educational validity reviewed locally |
| C01-04 | Explicit office handoff | Immutable-by-copy stage, explicit export, validate/inspect/extract | Controller executed; practice/work/lab, malformed and oversized cases |
| C01-05 | Keep claims and authority separate | NONE, UNVERIFIED_LOCAL_REVIEW; origin overlap retained in payload | Invalid authority, schema, desk, room, event, classification and extra field rejected |
| C01-06 | No network/provider/live work | Original restrictive CSP; adapter has no external API, execution or host bridge | Source inspected; no runtime network test because browser missing |
| C01-07 | Native room/desk integration, TMC, real review inbox | No integration in C01; contract only | Deferred for owner approved native gate; independent proof required |

Assumptions/deviations: Office alias proposed in existing 05 because canonical Office location was not established; labels are conceptual, not actual workstation IDs. Chose explicit JSON transport over native IPC to avoid changing active runtime. Source maps stay separate from review packets. Original checkpoint data is editable and can include keys; no blind grading or certification. Local browser executable was unavailable; actual layout, import/download behavior and WebView2 containment are unverified. Rollback is removal of staging candidate only; no original files altered.

Wayne handoff: read RELAY-HANDOFF.md, check manifest, run actual browser test and manually inspect scope/permission claims. Local implementation tests are not an independent pass.
