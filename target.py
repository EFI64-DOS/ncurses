# SPDX-License-Identifier: MIT
from pathlib import Path
import sys,re
out=Path(sys.argv[1])
inc=out/'include'
cfg=(inc/'ncurses_cfg.h').read_text()
# Configure describes the generator host. Keep only features supported by
# both target C libraries.
disable = """HAVE_SYS_IOCTL_H HAVE_SGTTY_H HAVE_SYS_PARAM_H HAVE_SYS_POLL_H
HAVE_GETTTYNAM HAVE_PATH_TTYS HAVE_SIGVEC HAVE_SIGACTION HAVE_ISSETUGID
HAVE_SYSCONF HAVE_TCGETPGRP HAVE_TSEARCH HAVE_FPATHCONF HAVE_SIZECHANGE
HAVE_LOCALECONV HAVE_LANGINFO_CODESET HAVE_POSIX_OPENPT USE_XTERM_PTY
HAVE_SETBUFFER HAVE_PUTENV HAVE_GETOPT_H HAVE_GETOPT_HEADER
HAVE_GETOPT HAVE_FORK HAVE_VFORK HAVE_WORKING_FORK HAVE_WORKING_VFORK
HAVE_REGEX_H_FUNCS HAVE_SYS_TIMES_H HAVE_TIMES HAVE_LINK HAVE_SYMLINK
HAVE_ALLOCA_H HAVE_SYS_SELECT_H HAVE_SELECT HAVE_SYS_TIME_SELECT
HAVE_NANOSLEEP HAVE_POLL_H HAVE_POLL USE_SIGWINCH HAVE_SYS_TIME_H TIME_WITH_SYS_TIME""".split()
cfg=re.sub(r'^#define ('+'|'.join(disable)+r') .*$', '',cfg,flags=re.M)
(out/'target').mkdir(exist_ok=True)
(out/'target/ncurses_cfg.h').write_text(cfg)
# Setup loads just one public header into the guest compiler's virtual FS.
s=(inc/'curses.h').read_text()
for h in ['ncurses_dll.h','unctrl.h']:
    s=s.replace('#include <'+h+'>',(inc/h).read_text().replace('#include <curses.h>',''))
s=s.replace('#include <stdnoreturn.h>', '')
for h in ['curses.h','ncurses.h']:
    (out/'target'/h).write_text(s)
private=(Path(__file__).parent/'upstream/ncurses/curses.priv.h').read_text()
private=private.replace('#  define NC_READ(fd, buf, count)\tread(fd, buf, (size_t)(count))',
    'extern int edos_nc_read(int, void *, size_t);\n#  define NC_READ(fd, buf, count) edos_nc_read(fd, buf, count)')
if 'extern int edos_nc_read' not in private:
    raise RuntimeError('Unexpected ncurses console read macro')
(out/'target/curses.priv.h').write_text(private)
# EMU2 also exports getch. Setup uses the wgetch macro.
gen=out/'ncurses/lib_gen.c'
text=gen.read_text()
if '#define getch edos_nc_getch' not in text:
    gen.write_text(text.replace('NCURSES_EXPORT(int) getch (void)',
        '#ifdef EDOS_KERNEL\n#define getch edos_nc_getch\n#endif\nNCURSES_EXPORT(int) getch (void)'))
