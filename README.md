# ncurses for EFI64-DOS

Keep this repository beside [system](https://github.com/EFI64-DOS/system) in the EFI64-DOS workspace. The combined CMake build fetches ncurses 6.6 into `upstream/` when absent. It runs the upstream host generators using a native C compiler, make, awk and Python 3, then cross-compiles separate kernel and musl archives. The generated headers and sources stay in the build directory.

Build the `ncurses`, `KERNEL.EXE`, `CURSES.EXE` and `NANO.EXE` targets. Text Setup uses the kernel archive. New SDK applications include `<curses.h>` and link `EFI64DOS::ncurses` after `find_package(efi64dos CONFIG REQUIRED)`. Guest TinyCC uses `-lncurses`. Replace the old PDCurses headers and recompile all callers.

This narrow-character port uses an embedded 256-color ANSI profile for the EFI64-DOS console. It supports raw input, keypad navigation, cursor visibility and timed input. The port uses the fixed palette from the sibling drivers repository for `color_content()`. There is no curses mouse driver. No external terminfo files are required.

The port is MIT licensed. The upstream [ncurses license](https://github.com/ThomasDickey/ncurses-snapshots/blob/f280fc4bdddc41bf0d7b8767d575073706301877/COPYING) is included with the SDK and guest compiler.
