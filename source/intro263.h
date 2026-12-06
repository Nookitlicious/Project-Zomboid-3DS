#ifndef PZ_INTRO263_H
#define PZ_INTRO263_H
#include <math.h>
/* New-world only; no blocking wait or nested GPU frame. */
static int intro263_stage(float seconds){return seconds<2.6f?0:seconds<5.2f?1:seconds<7.8f?2:3;}
static float intro263_alpha(float seconds){int stage=intro263_stage(seconds);float t=seconds-stage*2.6f;if(stage==3)return fminf(1.f,fmaxf(0.f,t/.65f));return fminf(1.f,fmaxf(0.f,fminf(t/.60f,(2.6f-t)/.55f)));}
static int intro263_can_start(float seconds){return seconds>=8.1f;}
#endif
