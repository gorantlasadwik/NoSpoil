# Architecture decisions

G0 decisions and their evidence live in [the research report](../research/G0-2026-12-31.md). This record describes the implementation.

1. Keep all schedule validation in Rust. Native callers use the library directly. The local page sends bounded JSON to a dedicated Wasm worker. A single worker owns each Wasm instance. Original can be rendered from the last parsed cue array after worker loss. No JavaScript approval can skip Rust validation.
2. Separate analysis from timing. Contextual features can suggest a word index. A manual mark is required. The review-only speech matcher rejects weak, missing, repeated and reordered evidence. It cannot authorise playback. No inferred future text appears in viewer UI.
3. Keep source bytes and interval changes separate. SRT numbering and unsupported metadata are protected. Exports reparse and compare every scheduled span. Atomic CLI creation uses synced sibling bytes and a no-replace hard link. Browser download handling belongs to the browser. Optional per-tab timing history uses sessionStorage with explicit consent and matching source checks. Clear session removes it. No native messaging. The Python jobs window starts only from a local command.
4. Use an app-mode browser window for Windows experimentation. Avoid a second native decoding stack until platform-specific access and accessibility are verified. Browser controls and the separate local companion have no site privileges. Host helpers are isolated, independently removable trials.
5. Use MIT for the original implementation. Research bindings, model packs, voices and third-party binaries are excluded from distribution. Pinned Cargo sources and notices are separate from the model inventory.
6. Retain Rust unless an identical Blood workload passes B01–B03. A short synthetic benchmark cannot justify a cross-language dependency. No tested platform warrants changing Original as default.
