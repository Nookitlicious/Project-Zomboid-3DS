#ifndef PZ_DEATH_H
#define PZ_DEATH_H
#include <stdio.h>
static void death_duration(float time,char *out,size_t n){unsigned long long mins=(unsigned long long)(time*6.0);snprintf(out,n,"Survived %llu days, %llu hours, %llu min",mins/1440,mins/60%24,mins%60);}
static int death_ready(float elapsed){return elapsed>=3.f;}
/* Fixed screen-space positions; never scroll away. */
#define DEATH_Y 64.f
#define WORLD_DEPTH_MAX .75f
#define DEATH_PANEL_DEPTH .94f
#define DEATH_TEXT_DEPTH .99f
static float death_scroll(float elapsed){(void)elapsed;return 0.f;}
#endif
