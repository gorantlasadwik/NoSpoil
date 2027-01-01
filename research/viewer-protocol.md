# NoSpoil field protocol · private pilot

**Status** • No interviews or viewer sessions have been collected in this workspace. The form and scoring tools have only been exercised with disposable software tests. The browser checkboxes do not replace the approved information sheet, informed consent process or a rights agreement. Do not contact participants or publish their responses without authority.

## R01 interviews

Include frequent subtitle users, caption-dependent viewers and subtitle editors. Offer an accessible format, breaks and a way to withdraw. Record a random interview ID and role group, the consent reference, study version and withdrawal contact in a separate restricted register. Keep contact details outside the repository. Ask participants to avoid identifying themselves or other people in examples.

1. Think of the last scene where the timing of a caption affected your experience. What did you notice first, and what happened next?
2. When did seeing a whole line early help you understand the scene? Describe a time when a shorter caption made reading harder.
3. How do speaker labels, sound descriptions and translation order affect the moment you understand a reveal?
4. How would you recover if a delayed line felt wrong? Which controls or keyboard commands would you need to reach quickly?
5. For editors, walk through a difficult timing decision. What information made the edit safe or unsafe? How did you check the exported file?

Keep one private note per observation. Record the task, problem, counterexample, consequence, accommodation requested, uncertainty, and whether the participant permitted quotation. Record missing evidence as unknown. Do not use interviews to score automatic timing. Summarize distinct observations without identities. Retain conflicting feedback. On withdrawal remove the associated notes and invalidate affected summaries.

## E01 independent annotation

Use [the annotation guide](annotation.md) and [offline annotator](annotate.html) on material authorized for processing. Reviewers work independently of the detector and each other. Preserve both judgments. Keep agreement on the first 30 clips separate from performance on unseen scenes. Partition by work and edition, protect translations and remove near duplicates before freezing. Both class agreement and onset agreement must meet the PRD criteria before expanding. Review-only UI checks and the 110 new authored detector examples supply neither reviewer.

## E02 collection

1. Freeze the [16 × 12 assignment](pilot-design.csv), approved clip editions, caption settings, accessibility accommodations and comprehension key before the first session. Each participant sees each assigned scene once. Precheck media rights and equipment. Use a fresh offline browser session. Keep the condition schedule away from the participant.
2. After consent, open the [offline response form](viewer-study.html). Enter only the assigned session number and caption-dependence answer. The facilitator plays the matching edition outside the form in the assigned order. Prevent replay of a scene in a different condition.
3. After each clip, ask the preset comprehension question first. Score with the frozen key without giving away the correct answer. Let the participant report early disclosure, comfort, distraction and willingness to use that timing again. Preference is a per-clip rating. Neither a pairwise comparison nor an inferred diagnosis is collected.
4. Stop whenever requested. Clearing discards unsaved responses. Save completed JSON files only to a private directory outside the project. Never commit responses, media, roster, answers or consent material. Withdrawn files and derived reports must be removed separately. If a clip is interrupted, record the protocol deviation privately. Never create an assumed score to complete a session.
5. From the Git root, run `python research/viewer_study.py research/pilot-design.csv` to verify the empty plan. For an actual private analysis append each authorized session JSON path as its own argument. The program rejects duplicates, missing ratings, unassigned participants, nonconsent, unexpected fields and sequence errors. It reconstructs conditions from the schedule. It cannot verify what a participant actually watched or independently confirm consent. Never mix test exports, clip editions or assignment versions.

## E03 interpretation

The local report compares edited minus original ratings and gives separate caption-dependent results. The tool reuses the repository's crossed participant and scene bootstrap with 5,000 draws for comprehension and premature disclosure. A positive comprehension difference and a negative early-disclosure difference favor editing. The comprehension lower bound must be strictly above −0.05. The early-disclosure check uses an upper bound below zero as a conservative diagnostic. Results from an incomplete design, a pilot or a small group cannot authorize deployment. Missing scene arms and groups with fewer than three contributors have no estimates. These internal summaries are private, even after small-group suppression.

Pre-register a separate powered follow-up, sampling plan, handling of missing outcomes, privacy policy and decision criteria. Use a new schedule and appropriate collection protocol. This form is only for the 16-session pilot. The evaluator always returns promotion false. Qualification requires human review of the independent evidence.
