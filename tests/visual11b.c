#define _POSIX_C_SOURCE 200809L
#define MAP11C_ROOT "map11b-fixture/map11b/"
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 dash_layout=0;assert(dashboard_hit(HUD_STATUS,2,160)==ACT_AIM);assert(dashboard_hit(HUD_STATUS,104,192)==ACT_AIM);assert(dashboard_hit(HUD_STATUS,105,175)==ACT_NONE);assert(dashboard_hit(HUD_STATUS,108,175)==ACT_TOUCH_STOMP);assert(dashboard_hit(HUD_STATUS,211,175)==ACT_NONE);assert(dashboard_hit(HUD_STATUS,214,175)==ACT_TOUCH_INTERACT);assert(dashboard_hit(HUD_STATUS,318,175)==ACT_NONE);
 dash_bag_single=1;assert(dashboard_hit(HUD_BAG,250,55)==ACT_INV0);assert(dashboard_hit(HUD_BAG,250,35)==ACT_PACK_TAB26);assert(dashboard_hit(HUD_BAG,250,135)==ACT_INV_NEXT);assert(dashboard_hit(HUD_BAG,200,180)==ACT_CONTEXT_DROP);dash_bag_single=0;assert(dashboard_hit(HUD_BAG,250,55)==ACT_LOOT0);
 Survival s={0};body_init(&s.body);s.hp=s.hunger=s.thirst=s.stamina=100;s.temperature=37;assert(inv_add(&s,FOOD));InvUI u={0};u.container=-1;u.selected=inv_first(&s,FOOD);InvDrag d;drag_begin(&d,&u,&s,0,20,55);d.single_panel=1;d.x=240;d.y=65;assert(!drag_finish(&d,&u,&queue,&s,sim_grid,0,0));assert(inv_find(&s,u.selected)>=0);
 hud_health_view=0;assert(dashboard_hit(HUD_HEALTH,270,40)==ACT_HEALTH_TREATMENT);assert(dashboard_hit(HUD_HEALTH,250,165)==ACT_HEALTH_TREATMENT);hud_health_view=1;assert(dashboard_hit(HUD_HEALTH,180,110)==ACT_PART_TREAT);assert(dashboard_hit(HUD_HEALTH,180,130)==ACT_PART_REMOVE);assert(dashboard_hit(HUD_HEALTH,180,151)==ACT_DISINFECT);assert(dashboard_hit(HUD_HEALTH,180,175)==ACT_APPLY_SPLINT);assert(dashboard_hit(HUD_HEALTH,150,40)==ACT_HEALTH_OVERVIEW);assert(hud_health_body_hit(50,40)==8);
 ui_art11b_init();assert(ui_art11b_ready);dash_draw(&s,0,s.hot,1,0,0,1,0,0,&queue);hud_draw(HUD_HEALTH,&s,sim_grid,0,0,0,10,18,30,0,0,0,0,&u,&queue);hud_draw(HUD_BAG,&s,sim_grid,0,0,0,10,18,30,0,0,0,0,&u,&queue);ui_art11b_free();assert(!ui_art11b_ready);
 info.x=309;info.y=104;info.pages=1;info.chunks=20;
 Map11Page bad={0};assert(!map11c_load(&bad,"map11b-fixture/map11b/bad.pzm",&info,1,0));assert(bad.state==-1);if(bad.allocated)C3D_TexDelete(&bad.tex);
 map11b_update(1,450,150,&info);for(int i=0;i<4;i++)map11b_update(1,450,150,&info);assert(map11b_valid);map11b_draw(450,150);
 map11b_touch(200,100,450,150);map11c_drag_update(1,100,100);assert(map11c_cx>540&&map11c_cx<550);map11c_drag_update(0,0,0);double x=map11c_cx;map11c_drag_update(1,10,10);assert(map11c_cx==x);
 for(int i=0;i<4;i++)map11b_update(1,450,150,&info);int a=0,b=0;for(int i=0;i<4;i++){a|=map11c_pages[i].state==1&&map11c_pages[i].x==1;b|=map11c_pages[i].state==1&&map11c_pages[i].x==2;}assert(a&&b);
 map11b_touch(200,199,450,150);assert(map11c_zoom==1);map11b_touch(40,199,450,150);assert(map11b_overview);map11b_update(1,450,150,&info);assert(map11b_valid);map11b_touch(280,199,450,150);assert(!map11b_overview&&map11c_zoom==0);map11b_close();for(int i=0;i<4;i++)assert(!map11c_pages[i].allocated);
 puts("PASS: dashboard actions, full inventory selection/drag safety, health tabs, atlas, continuous original map panning and CRC rejection");return 0;}
