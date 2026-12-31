"""Text coverage of the OPTION book lists scrolled to the end (long headwords are only drawn there), and of a DAY save
with an invalid stage number.

    python -X utf8 tools/debug/cover_lists.py [NAME ..]     -> work/qa/cover/lists/<name>/
"""
import concurrent.futures as cf, glob, os, subprocess, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'tools'))
from skill import SKILL  # noqa: E402

OPT = '520 -;8 start;150 -;8 down;60 -;8 start;1000 -;'
SCROLL = '6 down;24 -;' * 100 + '60 -'
UNLOCK = 'tools/debug/cards/unlock.mcd'
RUNS = {
    'tactics': (OPT + '8 circle;400 -;' + SCROLL, UNLOCK),
    'charfile': (OPT + '8 down;40 -;8 down;40 -;8 circle;400 -;' + SCROLL, UNLOCK),
    'guardians': (OPT + '8 right;40 -;8 circle;400 -;' + SCROLL, UNLOCK),
    'dictionary': (OPT + '8 down;40 -;8 right;40 -;8 circle;400 -;' + SCROLL, UNLOCK),
    'badstage': (None, 'work/cards/bad99.mcd'),  # day_load's route, on a save of event 99
}


def run(name):
    route, card = RUNS[name]
    cmd = [sys.executable, '-X', 'utf8', os.path.join(SKILL, 'scripts/emu.py'), glob.glob('build/disc1/*.cue')[0],
           '--out', f'work/qa/cover/lists/{name}', '--script', 'tools/debug/warp.lua', '--debugger',
           '--script', 'tools/lua/textcover.lua', '--frames', '7500', '--shot-every', '300', '--sheet',
           '--timeout', '2400', '--sav', card]
    cmd += ['--var', "EVENT='ovl:16'", '--var', f"WROUTE='{route}'"] if route else ['--var', "SCENE='day_load'"]
    return name, subprocess.run(cmd, capture_output=True).returncode


def main():
    os.chdir(REPO)
    names = sys.argv[1:] or list(RUNS)
    if 'badstage' in names:
        os.makedirs('work/cards', exist_ok=True)
        subprocess.run([sys.executable, 'tools/debug/save.py', 'tools/debug/cards/day01.mcd', '--file', 'GRDA',
                        '--event', '99', '--out', RUNS['badstage'][1]], check=True, capture_output=True)
    bad = 0
    with cf.ThreadPoolExecutor(3) as ex:
        for name, rc in ex.map(run, names):
            print('ok  ' if rc == 0 else 'FAIL', name, flush=True)
            bad += rc != 0
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
