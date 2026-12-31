#!/bin/sh
# Text coverage from nothing (the logs in work/qa/cover were cleaned after a release): every sweep of docs/status.md
# (26)-(28) on the current build, about an hour. Emulators queue for the shared slots (emu.py EMU_SLOTS), so the parts
# run side by side. Do not build meanwhile. Use: sh tools/debug/cover_all.sh ; exits with textcover's result.
cd "$(dirname "$0")/../.."
C=work/qa/cover
mkdir -p $C
cp build/strings.tsv $C/strings.tsv
cut -f1 build/strings.tsv | grep '^g23' > $C/g23_ids.txt
python -X utf8 tools/txd_sweep.py $C $C/txd_want.txt --all
TXD="$(python -c 'import os; print(os.path.abspath("work/qa/cover/txd_want.txt").replace(os.sep, "/"))')"
R="python -X utf8 tools/debug/regen.py --cover --timeout 3000"
# full lists, not --unshown: a swap only starts from a listed string that the screen draws by itself
vals() { python -X utf8 tools/cover_addrs.py "$@" | tr -d '\r'; }
draw() { $R --jobs 1 --only $2 --outdir "$C/vals_$1" --lua tools/lua/draw_sweep.lua --var "SLOTS=''" --var "VALS='$3'" --var FROM=2900; }

python -X utf8 tools/debug/recover_scen.py $C/g23_ids.txt $C/blk --jobs 3 > $C/blk.log 2>&1 &
{
  sh tools/debug/g13_sweep.sh
  OUT=$C/draw sh tools/debug/draw_sweep.sh
} > $C/tables.log 2>&1 &
{
  $R --jobs 3 --outdir $C/scenes --only $(awk -F'\t' '!/^#/ && $1 !~ /^(ev[0-9]|day_diary_)/ {print $1}' tools/debug/scenes.tsv)
  $R --jobs 2 --outdir $C/txd --lua tools/lua/txd_sweep.lua --var "TXD='$TXD'" --only title_load day_save day_load \
    day_save_write day_config opt_charfile_sweep opt_guardians_sweep opt_dictionary_sweep opt_tactics_sweep opt_replay_all replay_d2
  draw action tac_break "$(vals action)"
  draw exe "tac_break tac_item" "$(vals exe)"
  draw hen hen_unit "$(vals hen)"
  draw day "day_save day_next day_route" "$(vals day)"
  python -X utf8 tools/debug/cover_lists.py
} > $C/menus.log 2>&1 &
wait
grep -h FAIL $C/*.log
python -X utf8 tools/cover_waive.py
python -X utf8 "$(python tools/skill.py)/scripts/textcover.py" $C build/strings.tsv --waive docs/text_unshown.tsv
