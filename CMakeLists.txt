# SPDX-License-Identifier: MIT
prepare_source(ncurses ThomasDickey/ncurses-snapshots f280fc4bdddc41bf0d7b8767d575073706301877 ncurses/curses.priv.h)
set(gen "${CMAKE_CURRENT_BINARY_DIR}/generated")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS generate.py target.py upstream/VERSION)
file(CONFIGURE OUTPUT "${gen}/options.txt" CONTENT "@NCURSES_ARGS@" @ONLY)
if("${gen}/options.txt" IS_NEWER_THAN "${gen}/sources.txt" OR NOT EXISTS "${gen}/sources.txt" OR "${CMAKE_CURRENT_SOURCE_DIR}/generate.py" IS_NEWER_THAN "${gen}/sources.txt" OR "${CMAKE_CURRENT_SOURCE_DIR}/upstream/VERSION" IS_NEWER_THAN "${gen}/sources.txt")
    execute_process(COMMAND python3 "${CMAKE_CURRENT_SOURCE_DIR}/generate.py" "${gen}" ${NCURSES_ARGS} COMMAND_ERROR_IS_FATAL ANY)
endif()
set(private_header "${CMAKE_CURRENT_SOURCE_DIR}/upstream/ncurses/curses.priv.h")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${private_header}")
if("${gen}/sources.txt" IS_NEWER_THAN "${gen}/target/curses.priv.h" OR
   "${private_header}" IS_NEWER_THAN "${gen}/target/curses.priv.h" OR
   "${CMAKE_CURRENT_SOURCE_DIR}/target.py" IS_NEWER_THAN "${gen}/target/curses.priv.h")
    execute_process(COMMAND python3 "${CMAKE_CURRENT_SOURCE_DIR}/target.py" "${gen}" COMMAND_ERROR_IS_FATAL ANY)
endif()
file(STRINGS "${gen}/sources.txt" sources)
list(FILTER sources EXCLUDE REGEX "/lib_twait.c$")
configure_file("../musl-libc/upstream/arch/generic/bits/termios.h" "${gen}/target/edos-termios-bits.h" COPYONLY)
# Populate the fixed palette using the same RGB values as the console.
set(color_src "${CMAKE_CURRENT_SOURCE_DIR}/upstream/ncurses/base/lib_color.c")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${color_src}")
file(READ "${color_src}" color_body)
set(init_call "init_color_table(NCURSES_SP_ARG);")
string(FIND "${color_body}" "${init_call}" init_offset)
if(init_offset LESS 0)
    message(FATAL_ERROR "Cannot locate ncurses palette initialization")
endif()
string(REPLACE "${init_call}" "${init_call}
    for (int i = 0; i < COLORS; ++i) {
        unsigned rgb = EdosConsoleRGB(i);
        color_t *c = &SP_PARM->_color_table[i];
        c->red = ((rgb >> 16) * 1000 + 127) / 255;
        c->green = (((rgb >> 8) & 255) * 1000 + 127) / 255;
        c->blue = ((rgb & 255) * 1000 + 127) / 255;
    }" color_body "${color_body}")
file(GENERATE OUTPUT "${gen}/lib_color.c" CONTENT "#include <efi64dos/console_palette.h>\n${color_body}")
list(REMOVE_ITEM sources "${color_src}")
list(APPEND sources "${gen}/lib_color.c")
foreach(lib ncurses kernel_ncurses)
    add_library(${lib} STATIC ${sources} src/console.c)
    target_compile_options(${lib} PRIVATE -Os)
    target_compile_definitions(${lib} PRIVATE HAVE_CONFIG_H BUILDING_NCURSES NCURSES_STATIC NDEBUG
        tcgetattr=edos_nc_get tcsetattr=edos_nc_set tcflush=edos_nc_flush cfgetospeed=edos_nc_speed)
    target_include_directories(${lib} PUBLIC "$<BUILD_INTERFACE:${gen}/target>"
        PRIVATE ../drivers/include "${gen}/ncurses" upstream/ncurses "${gen}/include" upstream/include)
endforeach()
target_include_directories(kernel_ncurses BEFORE PRIVATE kernel)
target_link_libraries(kernel_ncurses PRIVATE kernel_platform)
target_link_libraries(ncurses PUBLIC EFI64DOS::runtime)
add_library(EFI64DOS::ncurses ALIAS ncurses)
install(TARGETS ncurses EXPORT efi64dosTargets ARCHIVE DESTINATION lib)
install(FILES "${gen}/target/curses.h" "${gen}/target/ncurses.h" "${gen}/include/term.h" "${gen}/include/unctrl.h" "${gen}/include/ncurses_dll.h" DESTINATION include)
install(FILES upstream/COPYING DESTINATION share/doc/efi64dos/ncurses)
target_compile_definitions(kernel_ncurses PRIVATE EDOS_KERNEL ${NEWLIB_CLOCK_FEATURES})
