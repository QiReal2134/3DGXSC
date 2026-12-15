"""Compile the walker, route and grid tests with the player's C++ toolchain."""
from pathlib import Path
import argparse
import hashlib
import subprocess

ROOT = Path(__file__).resolve().parents[1]
TARGETS = ('build_paths12', 'station_probe', 'survey_walk', 'motion', 'navwalk', 'barrier_probe')
CXX = ['g++', '-O3', '-std=c++17', '-static', '-s', '-finput-charset=UTF-8',
       '-fexec-charset=UTF-8', '-Wl,--no-insert-timestamp', '-Wl,--stack,33554432']
LIBS = ['-lcabinet', '-lole32', '-luuid', '-lwindowscodecs', '-ld3d11', '-ldxgi',
        '-lgdi32', '-luser32', '-lwinmm', '-lshell32']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('targets', nargs='*', help='default: '+' '.join(TARGETS))
    args = parser.parse_args()
    if not set(args.targets).issubset(TARGETS):
        parser.error('unknown target')
    (ROOT/'build').mkdir(exist_ok=True)
    for name in args.targets or TARGETS:
        dst = 'build/'+name+'.exe'
        args = CXX + ['tools/'+name+'.cpp', '-o', dst] + LIBS
        print('==>', subprocess.list2cmdline(args), flush=True)
        subprocess.run(args, cwd=ROOT, check=True)
        with (ROOT/dst).open('rb') as f:
            print(hashlib.file_digest(f, 'sha256').hexdigest(), dst, flush=True)


if __name__ == '__main__':
    main()
