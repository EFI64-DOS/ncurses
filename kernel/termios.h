// SPDX-License-Identifier: MIT
#pragma once
typedef unsigned char cc_t;
typedef unsigned int speed_t, tcflag_t;
#define NCCS 32
#include "edos-termios-bits.h"
int tcgetattr(int,struct termios *);
int tcsetattr(int,int,const struct termios *);
int tcflush(int,int);
speed_t cfgetospeed(const struct termios *);
