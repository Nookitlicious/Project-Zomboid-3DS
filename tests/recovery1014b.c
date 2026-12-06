#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){double x=101.5,y=101.5;surv.floor=0;W10Chunk *c=&chunks[0];c->x=c->y=10;c->state=4;assert(recovery_needed(x,y));assert(!recovery_step(&x,&y));assert(recovery_retry(x,y)&&c->state==0);c->state=1;assert(!recovery_retry(x,y));c->state=2;memset(c->grid,BLOCK_SOLID,sizeof c->grid);assert(recovery_needed(x,y));assert(!recovery_step(&x,&y));c->grid[21]=BLOCK_N;assert(!recovery_step(&x,&y));c->grid[21]=0;c->meta[21]=1;assert(!recovery_step(&x,&y));c->meta[21]=0;assert(recovery_step(&x,&y)&&x==101.5&&y==102.5);assert(!recovery_needed(x,y));assert(!recovery_retry(x,y));puts("PASS: failed chunk retry; loading guard; no wall crossing, room change or unverified relocation; adjacent recovery");return 0;}
