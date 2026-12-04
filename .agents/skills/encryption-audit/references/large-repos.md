# Large repositories

The scanner is built to handle big repos without loading them into the agent's context.

## How it works

- **Folder by folder.** The scanner treats each top-level folder as one chunk (files in the root are the chunk `.`). After each chunk it saves progress to `<out>/state.json`.
- **Resume.** `--resume` continues a stopped run. It only reuses the saved progress if the git commit, the folder and the `--since` ref are the same. Otherwise it starts again. A scan that finished writes `"complete": true` in `state.json`.
- **Incremental.** `--since <git-ref>` scans only files changed since that ref (committed or in the working tree, as `git diff` shows them).
- **Skips by default, and lists what it skipped** (in `findings.json` under `skipped`, and in the report):
  - vendored or generated folders: `node_modules`, `vendor`, `third_party`, `third-party`, `bower_components`, `dist`, `build`, `target`, `.venv`, `venv`, `Pods`, `.gradle`;
  - generated files: minified files, `*_pb2.py`, `*.pb.go`, `*.generated.*`, `*.g.dart`, files whose first lines say "do not edit", "code generated" or "@generated";
  - binary files (except `.der`, and keystore files, which are reported by name);
  - files larger than 2 MB.
  The list is capped at 300 entries. `skipped_total` has the full count.
- **Never load whole large files into context.** The agent works from the scanner's matches (file, line, short evidence). It opens only the lines it needs.

## Agent guidance

1. Run the scan script once. Read `findings.json` and the summary, not the source tree.
2. For the biggest groups (for example 400 identical SHA-1 uses), report one group with counts and a few example locations, not 400 rows.
3. Open source files only around High-priority findings, and only a few lines each.
4. If the repo is a monorepo, run once per service with `--path` or `--since`, then merge the results in the report.
5. If a run stops (timeout, interruption), run it again with `--resume`.
6. If a skipped folder holds your own code (for example a folder named `build` with real sources), scan it on its own with `--path`.
7. Say in the report which folders were skipped and why.

## Limits

- Chunks are top-level folders. One huge top-level folder is one chunk. If it is too slow, scan its sub-folders with `--path`.
- `--resume` does not save partial work inside a chunk.
