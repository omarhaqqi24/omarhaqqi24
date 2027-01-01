# Change History & Audit Log

This directory tracks every structural, visual, and functional change made to the `omarhaqqi24` GitHub Profile repository.

## Purpose
- Provide a transparent, chronological trace of all modifications made to files in this repository.
- Make it easy to review why a design iteration or technical change was introduced, and which files were affected.

## Contents

| File | Description |
| :--- | :--- |
| [`changes.log`](./changes.log) | Chronological append-only log of all changes made across the repository. |

## Log Entry Format

Every change entry in `changes.log` follows a consistent, human- and machine-readable block format:

```text
================================================================================
[YYYY-MM-DD HH:MM:SS +07:00] <CHANGE_ID> — <Short Summary>
--------------------------------------------------------------------------------
Reason  : Why the change was made / user request context
Files   :
  [NEW]    path/to/created/file
  [MODIFY] path/to/modified/file
  [DELETE] path/to/deleted/file
Details :
  - Bullet summary of key changes
  - Verification status
================================================================================
```

## Policy
- **Append-only**: Never overwrite past entries; always append new entries at the bottom of `changes.log`.
- **Mandatory tracking**: Every future change to `README.md`, `scripts/`, `assets/`, `.github/`, `PLANS/`, `index.html`, or other project files must be recorded in `history/changes.log`.
