// SPDX-License-Identifier: MIT
#include <efi64dos.h>
#ifndef EDOS_KERNEL
#include <poll.h>
#endif
#include <curses.priv.h>

// The console has a fixed ANSI dialect, including CSI (not SS3) arrows.
// Use the capability names from the generated term.h instead of table offsets.
NCURSES_EXPORT(const TERMTYPE2 *)
_nc_fallback2(const char *name)
{
    static NCURSES_SBOOL flags[BOOLCOUNT];
    static short numbers[NUMCOUNT];
    static char *strings[STRCOUNT];
    static TERMTYPE2 profile = {
        .term_names = "edos-256color|edos|EFI64-DOS ANSI console",
        .Booleans = flags, .Numbers = numbers, .Strings = strings,
        .num_Booleans = BOOLCOUNT, .num_Numbers = NUMCOUNT, .num_Strings = STRCOUNT
    };
    (void)name;
#undef CUR
#define CUR profile.
    memset(numbers, -1, sizeof numbers);
    columns = fb_width() ? fb_width()/8 : 80;
    lines = fb_height() ? fb_height()/16 : 25;
    max_colors = 256;
    max_pairs = 256;
    auto_right_margin = TRUE;
    back_color_erase = TRUE;
    cursor_address = "\033[%i%p1%d;%p2%dH";
    clear_screen = "\033[2J\033[H";
    clr_eol = "\033[K";
    cursor_invisible = "\033[?25l";
    cursor_normal = "\033[?25h";
    enter_bold_mode = "\033[1m";
    enter_reverse_mode = "\033[7m";
    exit_attribute_mode = "\033[0m";
    set_a_foreground = "\033[38;5;%p1%dm";
    set_a_background = "\033[48;5;%p1%dm";
    orig_pair = "\033[39;49m";
    key_up = "\033[A"; key_down = "\033[B";
    key_right = "\033[C"; key_left = "\033[D";
    key_home = "\033[H"; key_end = "\033[F";
    key_ppage = "\033[5~"; key_npage = "\033[6~";
    key_dc = "\033[3~"; key_ic = "\033[2~";
    key_btab = "\033[Z";
    key_backspace = "\177";
    return &profile;
#undef CUR
}

static struct termios modeState = {
    .c_lflag=ICANON | ECHO | ISIG, .c_iflag=ICRNL, .c_oflag=OPOST,
    .c_cc={[VERASE]=8,[VKILL]=21,[VEOF]=4,[VINTR]=3}
};

int edos_nc_get(int fd, struct termios *state) {
    *state=modeState;
    return 0;
}
int edos_nc_set(int fd, int action, const struct termios *state) {
    if (edos_tty_raw(!(state->c_lflag & ISIG)) < 0) return -1;
    modeState=*state;
    return 0;
}
speed_t edos_nc_speed(const struct termios *state) { return B38400; }

static int pending=-1;
int _nc_timed_wait(const SCREEN *sp, int mask, int ms, int *remaining) {
    int result=0;
    if (!(mask&TW_INPUT)) {
        if (ms>0) usleep(ms*1000);
    } else {
#ifdef EDOS_KERNEL
        unsigned char ch;
        while (pending<0) {
            if (read(0,&ch,1)==1) { pending=ch; break; }
            if (!ms) break;
            usleep(1000);
            if (ms>0) --ms;
        }
        if (pending>=0) result=TW_INPUT;
#else
        struct pollfd input={sp->_ifd,POLLIN,0};
        if (poll(&input,1,ms)>0 && (input.revents&POLLIN)) result=TW_INPUT;
#endif
    }
    if (remaining) *remaining=result ? ms : 0;
    return result;
}
int edos_nc_read(int fd, void *buf, size_t len) {
#ifdef EDOS_KERNEL
    if (!len || !_nc_timed_wait(NULL,TW_INPUT,-1,NULL)) return 0;
    *(unsigned char *)buf=pending;
    pending=-1;
    return 1;
#else
    return read(fd,buf,len);
#endif
}
int edos_nc_flush(int fd,int which) {
    unsigned char ch;
    pending=-1;
#ifdef EDOS_KERNEL
    while (read(0,&ch,1)==1) {}
#else
    struct pollfd in={0,POLLIN,0};
    while (poll(&in,1,0)>0 && (in.revents&POLLIN) && read(0,&ch,1)==1) {}
#endif
    return 0;
}
