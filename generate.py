# SPDX-License-Identifier: MIT
"""Run upstream's host generators, retaining only target sources and headers."""
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
import tempfile

root = Path(__file__).resolve().parent
output = Path(sys.argv[1]).resolve()
output.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp, (output/'configure.log').open('w') as log:
    work = Path(tmp).resolve()
    (work/'src').symlink_to(root/'upstream', target_is_directory=True)
    def run(*cmd):
        sp.run(cmd, cwd=work, stdout=log, stderr=sp.STDOUT, check=True)
    run('sh','src/configure','--without-ada','--without-cxx','--without-cxx-binding',
        '--without-tests','--without-progs','--without-debug','--disable-widec',
        '--disable-database','--with-fallbacks=ansi','--without-manpages','--disable-ext-mouse',
        '--disable-home-terminfo','--without-pthread','--disable-sigwinch', *sys.argv[2:])
    # The target provides its own embedded profile instead of running host tic.
    (work/'ncurses/fallback.c').touch()
    for part in ['include','ncurses']:
        run('make','-C',part,'sources')
    cmds = sp.check_output(['make','-n','-C','ncurses'],cwd=work,text=True)
    for part in ['include','ncurses']:
        dest = output/part
        dest.mkdir(exist_ok=True)
        for f in (work/part).iterdir():
            if f.suffix in ('.h','.c'):
                shutil.copyfile(f,dest/f.name)
    sources = []
    for f in re.findall(r' -c (\S+\.c) -o ',cmds):
        if Path(f).name == 'fallback.c':
            continue
        path = (work/'ncurses'/f).resolve()
        sources.append(str(output/'ncurses'/path.name if work in path.parents else path))
    if len(sources)<100:
        raise RuntimeError("Incomplete ncurses source list")
    (output/'sources.txt').write_text('\n'.join(sources)+'\n')
