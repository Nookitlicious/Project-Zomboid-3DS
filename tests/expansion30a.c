#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 for(int i=0;i<MENU_ROW_COUNT;i++){assert(frontend_menu_hit252(50,MENU_ROW_Y+i*MENU_ROW_STEP+5)==i);assert(frontend_menu_hit252(50,MENU_ROW_Y+i*MENU_ROW_STEP+MENU_ROW_H)==-1);}
 assert(frontend_menu_hit252(5,40)==-1&&frontend_menu_hit252(50,200)==-1);
 assert(t30_menu_hit(40,215)==-1&&t30_menu_hit(200,215)==1&&t30_menu_hit(200,200)==0);
 assert(world_low_decor30a(0,0,0,0,64,64,-32));assert(!world_low_decor30a(VIEW_WALL,0,0,0,64,64,-32));assert(!world_low_decor30a(VIEW_OPENING,0,0,0,64,64,-32));assert(!world_low_decor30a(16,0,0,0,64,64,-32));assert(!world_low_decor30a(0,0,BLOCK_SOLID,0,64,64,-32));assert(!world_low_decor30a(0,0,0,4,64,64,-32));assert(!world_low_decor30a(0,0,0,1,64,64,-32));assert(!world_low_decor30a(0,1,0,0,64,64,-32));assert(!world_low_decor30a(0,0,0,0,64,96,-96));
 for(int z=0;z<4;z++)for(int a=-40;a<=40;a++)for(int b=-40;b<=40;b++){
  int floor=world_tile_key30a(z,VIEW_FLOOR,0,a,b),decor=world_tile_key30a(z,0,1,a,b),actor=world_actor_key30a(z,0,0,63);assert(floor<decor&&decor<actor);assert(!world_key_object30a(decor));assert(world_key_object30a(actor));assert(world_tile_key30a(z,VIEW_WALL,0,1,1)>actor);assert(world_tile_key30a(z,VIEW_WALL,0,-1,-1)<actor);if(z<3)assert(actor<world_tile_key30a(z+1,VIEW_FLOOR,0,-40,-40));
 }
 assert(world_actor_visible11g(0,1,1,0)==0&&world_actor_visible11g(0,0,1,1)==0);
 t30_start();assert(t30_step==T30_WALK);t30_tick(10,0,1,1,1,1,1,1);assert(t30_step==T30_WALK);t30_tick(.7,1,0,0,0,0,0,0);assert(t30_step==T30_JOG);t30_tick(.7,1,0,0,0,0,0,0);assert(t30_step==T30_JOG);t30_tick(.7,1,1,0,0,0,0,0);assert(t30_step==T30_SNEAK);t30_tick(.7,1,0,1,0,0,0,0);assert(t30_step==T30_INTERACT);t30_tick(1,0,0,0,1,0,0,0);assert(t30_step==T30_INTERACT);t30_interacted=1;t30_tick(1,0,0,0,1,0,0,0);assert(t30_step==T30_BAG);t30_tick(1,0,0,0,1,0,0,0);assert(t30_step==T30_LOOT);t30_tick(1,0,0,0,1,0,0,0);assert(t30_step==T30_LOOT);t30_looted=1;t30_tick(1,0,0,0,0,0,0,0);assert(t30_step==T30_COMBAT);t30_tick(1,0,0,0,0,1,0,0);assert(t30_step==T30_HEALTH);t30_tick(1,0,0,0,0,0,1,0);assert(t30_step==T30_CRAFT);t30_tick(1,0,0,0,0,0,0,1);assert(t30_step==T30_DONE);t30_tick(6,0,0,0,0,0,0,0);assert(!t30_active);t30_pending=1;t30_reset();assert(!t30_pending);
 game_screen=0;menu_page=8;draw_hud(30,0,0);menu_page=0;draw_hud(30,0,0);
 puts("PASS: seven menu hit regions, tutorial steps require real actions, terrain/decor/actors/structural ordering, wall/floor/LOS safeguards, mocked menu drawing");return 0;
}
