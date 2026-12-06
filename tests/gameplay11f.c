#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static unsigned char g[CELLS];
static Survival s;
int main(void){
 int c=10*SIDE+10;g[c]=BLOCK_W;
 /* Original reach falsely accepted a target just beyond a blocking edge. */
 assert(!reach(g,9.90f,10.5f,10.01f,10.5f));assert(!reach(g,10.01f,10.5f,9.90f,10.5f));
 g[c]=DOOR_W;assert(!reach(g,9.99f,10.5f,10.01f,10.5f));g[c]=0;assert(reach(g,9.99f,10.5f,10.01f,10.5f));
 g[c]=BLOCK_W;assert(!reach(g,9.5f,9.5f,10.5f,10.5f));g[c]=0;assert(reach(g,9.5f,9.5f,10.5f,10.5f));
 g[c]=BLOCK_W;body_init(&s.body);s.hp=100;s.stamina=100;s.nz=1;s.z[0]=(Enemy){.x=9.90f,.y=10.5f,.hp=3};s.windup[0]=.01f;assert(combat_attack_zombie(&s,g,0,10.01f,10.5f,.03f));assert(s.hp==100&&!s.windup[0]);assert(combat_grab_speed(&s,g,10.01f,10.5f)==1);assert(combat_target(&s,g,10.01f,10.5f,0,2)==-1);
 g[c]=0;s.windup[0]=.01f;s.z[0].floor=1;assert(!combat_attack_zombie(&s,g,0,10.01f,10.5f,.03f));assert(s.hp==100&&!s.windup[0]);s.z[0].floor=0;s.windup[0]=.01f;assert(combat_attack_zombie(&s,g,0,10.01f,10.5f,.03f));assert(s.hp<100);
 /* Same rules apply upstairs, no attacks through a closed window edge. */
 floors_ready=floor_live_ready=1;s.floor=1;s.z[0].floor=1;s.hp=100;s.windup[0]=.01f;floor_live[0][c]=BLOCK_W;assert(combat_attack_zombie(&s,level_grid(g,1),0,10.01f,10.5f,.03f));assert(s.hp==100);
 assert(world_lower_hide11f(VIEW_WALL,0,1,2,2,1,1,1,0));assert(!world_lower_hide11f(VIEW_WALL,0,1,2,2,1,1,0,0));assert(!world_lower_hide11f(VIEW_FLOOR,0,1,2,2,1,1,1,0));assert(!world_lower_hide11f(VIEW_WALL,0,1,2,3,1,1,1,0));assert(!world_lower_hide11f(VIEW_WALL,0,1,2,2,1,1,1,1));
 assert(world_wall_shade11f(1,1,1,0,0)==1);assert(world_wall_shade11f(1,1,1,0,1)==.8f);assert(world_wall_shade11f(1,0,1,0,1)==1);
 assert(wall_player_alpha(VIEW_WALL,1,1,10,10,180,70,40,70,200,120,1,60)<1);
 puts("PASS: strict bidirectional wall/door/corner contact, canceled blocked attack, no cross-floor damage, open contact, upstairs collision, lower-story cutaway guards and same-tile fade");return 0;
}
