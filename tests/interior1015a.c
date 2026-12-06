#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 /* The old int+float expression rounds up into the next tile at Kentucky scale. */
 int origin=13211-24;float local=nextafterf(25.f,0.f);volatile float old=origin+local;
 assert((int)old==13212);double x=global_position1015a(origin,local);assert((int)x==13211);
 W10Chunk *c=&chunks[0];c->x=1321;c->y=181;c->state=2;c->grid[12]=BLOCK_SOLID;
 assert(stair109_walkable(x,1811.5,0));assert(!stair109_walkable(old,1811.5,0));
 assert(!recovery_needed(x,1811.5));assert(recovery_needed(old,1811.5));
 assert(world_scene_shade1015a(0,1,0,1,VIEW_FLOOR,1)==.62f);
 assert(world_scene_shade1015a(0,0,0,1,VIEW_FLOOR,1)==1.f);
 assert(world_scene_shade1015a(0,1,0,1,0,1)==1.f);
 assert(world_scene_shade1015a(0,1,0,1,VIEW_FLOOR,0)==1.f);
 assert(world_scene_shade1015a(1,1,0,1,VIEW_FLOOR,1)==0.f);
 assert(world_exterior_conceal1010(0,1,0,0));
 puts("PASS: Kentucky-scale boundary rounding reproduction and fix, collision guard, remembered ground only, unseen decorations concealed");return 0;
}
