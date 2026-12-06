#ifndef PZ_CLOCK12_H
#define PZ_CLOCK12_H
/* Save v7 stores 240 legacy calendar units/day. Preserve that representation,
 * change only the conversion from active real seconds; physics retains dt. */
#define CLOCK12_DAY_SECONDS 5400.0
#define CLOCK12_DAY_UNITS 240.0
static float clock12_delta(float seconds){return seconds>0?(float)(seconds*(CLOCK12_DAY_UNITS/CLOCK12_DAY_SECONDS)):0.f;}
#endif
