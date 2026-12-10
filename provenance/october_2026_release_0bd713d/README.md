# Original October 2026 release commit 0bd713d

Several CI checks run the unchanged original scripts against a clean checkout of the original release commit `0bd713d97e8d519df5700ef473da34aba4495223`. That commit's Git history is kept in a private development repository, but every file in it is held in this repository byte for byte, so the commit can be rebuilt exactly:

```bash
python scripts/data_rebuild/rebuild_october_release_commit.py /path/to/new/folder
```

The script copies the 192 release files into a new Git repository, checks each file against its recorded blob hash, and recreates the commit from its recorded raw object. It stops unless the tree is `cd1f1d162ef81a0f1bb9712e3360102b95dc92f1` and the commit is `0bd713d97e8d519df5700ef473da34aba4495223`.

| File | Contents |
| --- | --- |
| `tree_listing.txt` | `git ls-tree -r` of the release commit: mode, blob hash and path of all 192 files |
| `commit_object.txt` | The release commit's raw Git object, including its GitHub signature |
| `gitignore` | The release's `.gitignore`, which this repository has since changed |

Two other release files also differ from their current versions. Their release bytes are kept as `documentation/previous_october_release/README_2026-10-29.md` (root `README.md`) and `documentation/previous_october_release/documentation__README_2026-10-29.md` (`documentation/README.md`).
