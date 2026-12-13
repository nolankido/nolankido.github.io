# Author-discovery release: Turn 43 acceptance tree preservation

Reviewed December 2, 2026. Parent candidate `7a326d42aa61de0922f932366700bea8b64e6ef2`; main `b7a354a752da816b11ebf5771b25cd3417ca0f76`.

Turn 42 binds the completed worktree tree to the publication checkpoint, but a passing acceptance process could itself leave altered generated output before the final snapshot. Reproduced in real local Git worktrees using synthetic build and acceptance subprocesses: three new negative controls replaced, added or removed a publishable file during acceptance. All three failed against the previous driver because it still issued a passing receipt (11/14 test methods passed on that baseline).

Capture the exact candidate tree after both builds and before the acceptance command. Compare it with the final tree before recording a passing receipt. Only an existing regular search-audit report content modification is permitted, without file type or mode changes. Its own real audit and snapshot checks remain mandatory. Record both tree IDs in the receipt while retaining version 2 compatibility for the newly pinned candidate. Preserve the isolated real staging index and ignored test caches. This checks lasting tree changes, not temporary mutations restored before the final snapshot or concurrent-writer attacks. No remote mutations are part of the driver.

Actual local execution: 16/16 worktree rebuild tests passed after repair (six more than Turn 42). The tested code blobs are 68e2e4716a3e403874b1bf1b7bf4bb499766e5f9 and b85da2c500f941308866c14fc393ce599d1280d5. The committed file hashes must match before advancing the branch.

Direct Git checkout still fails DNS resolution (exit 128). html5lib is absent. The isolated worktree tests do not constitute full website acceptance. No public HTML, authored content, search audit counts, main ref, production deployment, workflow or paid service changed. Full deterministic build, regenerated audit, full local and browser validation, merge and live exact-byte checks remain required.
