# PRIVATE — Part 4 solution and regeneration

Never include this directory in player materials. Exact completion value:
`FLAG{l@tv3r1a}`. No other flags belong in this mission.

From repository root:

```bash
python3 missions/borrowed-tools/organizer/generate.py \
  --output missions/borrowed-tools/player \
  --solution missions/borrowed-tools/organizer/answers.private.json
python3 missions/borrowed-tools/player/check.py \
  --answers missions/borrowed-tools/organizer/answers.private.json
```

The generator's single fixture supplies logs, the private expected worksheet,
and canonical SHA-256 field commitments embedded in the checker. A generated
student directory also includes the README and blank answer template. The full
reference worksheet stays here, not in the player checker. Commitments avoid
handing out a literal answer table; they are not an anti-cheat mechanism. Time
commitments normalize aware timestamps to UTC, and citation commitments sort
unique event IDs. It never runs recorded commands. The JSON worksheet beside
this document is the exact complete solution.

- Suspicious session: `ssh-visitor-42`, account `relay_guest`, source `192.0.2.77`.
- Host: `office-relay`. Login `s-auth` at 11:00 UTC lacks an approval.
- Workflow GUIDs `s-guid-0`, `s-guid-1`, `s-guid-2`, `s-guid-3` correspond to
  `s-proc-0` through `s-proc-3`: sshd, shell, tar, curl.
- Both tar and curl are children of the shell, not of each other.
- Network event `s-net` is keyed to `s-guid-3` and this session; it records
  8192 bytes to `203.0.113.88:443` at `2026-11-16T11:03:02Z`.
- Approved comparison: `ssh-maint-17`, `relay_maint`, `192.0.2.10`, same host.
  `maint-2026-17` authorizes 09:00 inclusive to 10:00 exclusive UTC and
  `198.51.100.20`. Events `m-auth`, `m-proc-0` through `m-proc-3`, and
  `m-net` demonstrate the complete similar legitimate workflow.
- PIDs 4100–4103 recur in both sessions. They must not be joined across sessions.
- Cite all 12 log event IDs once, including the benign comparison. The approval
  ID is separate, not part of the log citation set.

This supports an unauthorized-session finding within the fictional evidence,
not attribution or a claim that tar/curl are malicious. IPs are RFC documentation
ranges; all accounts, activity, approvals and timestamps are synthetic.
