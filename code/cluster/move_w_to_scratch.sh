#!/bin/bash
# move_w_to_scratch.sh -- move the saved Pauli operators W(t) of the PP-NQS runs from Slate to scratch, leaving symlinks so
# queued contraction jobs still find them at the path they were submitted with. Results, logs and states stay on Slate.
#
#   bash move_w_to_scratch.sh            # move
#   DRY=1 bash move_w_to_scratch.sh      # only print what would move
#
# Per W folder (<run>/dyn_cut*_w*/W under SLATE_ROOT):
#   no pp_<label> job queued or running  -> the whole folder moves to SCRATCH_ROOT/<same path>/W and <run>/W becomes a
#                                           symlink, so later propagations of that run (resubmissions) write to scratch too
#   a pp_<label> job queued or running   -> only its finished W_*_t*.bin files move, one symlink each (save_w writes .tmp
#                                           and renames, so a .bin is always complete); the folder and its open log stay.
#                                           Run the script again later (or in a loop, see below) to move the newer steps.
# Loop while propagations run (inside tmux/screen on a login node):
#   while true; do bash move_w_to_scratch.sh >> ~/move_w.log 2>&1; sleep 1800; done
# Scratch purges files after 30 days: the post stage combines the chunks into results/ (on Slate); W(t) is left to the purge.
set -uo pipefail
SLATE_ROOT="${SLATE_ROOT:-/N/slate/$USER/PP-NQS}"
SCRATCH_ROOT="${SCRATCH_ROOT:-/N/scratch/$USER/PP-NQS}"
DRY="${DRY:-0}"   # MIN_AGE (minutes, default 20): age a step file of a running propagation must have before it moves
run() { if [ "$DRY" = 1 ]; then echo "  [dry] $*"; else "$@"; fi; }

queued=" $(squeue -h -u "$USER" -O name:200 2>/dev/null | tr -s ' \n' ' ') "
moved=0
while IFS= read -r w; do
    [ -L "$w" ] && continue
    rel="${w#$SLATE_ROOT/}"; dest="$SCRATCH_ROOT/$rel"
    active=0
    for f in "$w"/propagate_*.csv; do
        [ -e "$f" ] || continue
        label=$(basename "$f" .csv); label=${label#propagate_}
        case "$queued" in *" pp_$label "*) active=1 ;; esac
    done
    size=$(du -sh "$w" 2>/dev/null | cut -f1)
    if [ "$active" = 0 ]; then
        echo "folder  $rel ($size) -> scratch"
        run mkdir -p "$dest" || continue
        # 2026-11-09 bug fix: per-file links left by an earlier pass (Slate W/f -> scratch W/f) must NOT be rsynced: rsync -a
        # copies them as links over the real scratch files, which then point to themselves (bilayer 8×8 lost t0–t6 this way).
        # Their targets are already on scratch, so the links are simply removed first.
        while IFS= read -r l; do
            [ "$(readlink "$l")" = "$dest/$(basename "$l")" ] && [ -f "$dest/$(basename "$l")" ] && [ ! -L "$dest/$(basename "$l")" ] &&
                run rm -f "$l" || { echo "  WARNING: unexpected link $l -> $(readlink "$l"); folder left as it is"; continue 2; }
        done < <(find "$w" -maxdepth 1 -type l 2>/dev/null)
        if run rsync -a --no-links --remove-source-files "$w"/ "$dest"/; then
            run find "$w" -depth -type d -empty -delete
            if [ -e "$w" ]; then echo "  WARNING: $w not empty after rsync; left as it is"; continue; fi
            run ln -s "$dest" "$w"; moved=$((moved + 1))
        else
            echo "  WARNING: rsync failed for $w; nothing deleted"
        fi
    else
        n=0
        # only steps untouched for MIN_AGE minutes: right after the rename Slate can still update size/mtime, and rsync then
        # keeps the source ("Skipping sender remove for changed file"); such files are picked up on the next pass
        while IFS= read -r f; do
            run mkdir -p "$dest"
            if run rsync -a --remove-source-files "$f" "$dest"/ 2>/dev/null && [ ! -e "$f" -o "$DRY" = 1 ]; then
                run ln -s "$dest/$(basename "$f")" "$f"; n=$((n + 1))
            fi
        done < <(find "$w" -maxdepth 1 -type f -name 'W_*_t*.bin' -mmin +"${MIN_AGE:-20}" 2>/dev/null | sort)
        echo "running $rel ($size before): moved $n finished step file(s), folder stays until its propagation ends"
    fi
done < <(find "$SLATE_ROOT" -type d -name W -path '*/dyn_cut*' 2>/dev/null | sort)
echo "done: $moved folder(s) replaced by symlinks"
quota 2>/dev/null | grep -E '^slate|Filesystem' || true
