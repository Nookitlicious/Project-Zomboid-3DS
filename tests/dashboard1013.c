#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 Survival s={0};body_init(&s.body);s.hp=s.hunger=s.thirst=s.stamina=100;s.temperature=37;
 int m[DASH_MOODLES];moodle_levels(&s,m);for(int i=0;i<DASH_MOODLES;i++)assert(!m[i]);
 s.hunger=5;s.thirst=10;s.stamina=20;s.hp=40;s.fatigue=75;s.wetness=60;s.temperature=35.5f;s.bleeding=.5f;
 moodle_levels(&s,m);assert(m[0]==4&&m[1]==4&&m[2]>=3&&m[3]>0&&m[7]>0&&m[8]>0&&m[9]>0&&m[10]>0&&!m[11]);
 for(int d=0;d<3;d++){dash_layout=d;int y=d?140:175;assert(dashboard_hit(HUD_STATUS,20,y)==ACT_AIM);assert(dashboard_hit(HUD_STATUS,d?100:160,y)==ACT_TOUCH_STOMP);assert(dashboard_hit(HUD_STATUS,d?180:260,y)==ACT_TOUCH_INTERACT);assert(dashboard_hit(HUD_STATUS,250,55)==ACT_MOODLE_PAGE);for(int i=0;i<5;i++){assert(dashboard_hit(HUD_STATUS,i*64+30,225)==dashboard_actions[i]);assert(dashboard_hit(HUD_STATUS,d?i*64+30:D11_HOT_X+i*D11_HOT_W+20,d?170:135)==ACT_HOT0+i);}dash_draw(&s,0,s.hot,1,0,0,0,0,0,&queue);}
 dash_layout=0;assert(dashboard_hit(HUD_STATUS,20,135)==ACT_HEALTH);assert(dashboard_hit(HUD_STATUS,160,55)==ACT_EQUIP_PAGE);assert(dash_moodle_at(&s,235,48)==0);assert(dash_moodle_at(&s,253,48)==-1);
 int tabbed[]={HUD_BAG,HUD_HEALTH,HUD_SKILLS,HUD_CRAFT,HUD_RECIPES,HUD_IMPORTED,HUD_PROJECT,HUD_GARDEN,HUD_MAP,HUD_OPTIONS,HUD_EQUIP};for(int j=0;j<sizeof(tabbed)/sizeof(*tabbed);j++){assert(!dash_top_tabs(tabbed[j]));for(int i=0;i<4;i++)assert(dashboard_hit(tabbed[j],2+i*53+25,20)==ACT_NONE);for(int i=0;i<6;i++)assert(dashboard_hit(tabbed[j],i*320/6+10,225)==dash_nav_actions[i]);}
 assert(dashboard_hit(HUD_BAG,250,10)==ACT_MOODLE_PAGE);for(int i=0;i<5;i++){assert(dashboard_hit(HUD_BAG,25,49+i*16)==ACT_INV0+i);assert(dashboard_hit(HUD_BAG,185,49+i*16)==ACT_LOOT0+i);}
 assert(inv_add(&s,FOOD));InvUI u={0};u.selected=inv_first(&s,FOOD);InvDrag d;drag_begin(&d,&u,&s,0,20,55);d.x=200;d.y=222;assert(!drag_finish(&d,&u,&queue,&s,sim_grid,0,0));assert(!s.hot[2]);assert(inv_equip_slot(&s,u.selected,6));assert(s.hot[2]==u.selected);assert(inv_find(&s,u.selected)>=0);
 for(int i=0;i<10;i++)assert(dashboard_hit(HUD_SHORTCUTS,10+i%2*160,33+i/2*35)==dash_shortcuts[i]);
 for(int i=0;i<6;i++)assert(dashboard_hit(HUD_HEALTH,i*320/6+10,225)==dash_nav_actions[i]);
 for(int cat=0;cat<4;cat++){recipe_category=cat;assert(dashboard_hit(HUD_CRAFT,20,33+cat*24)==ACT_RECIPE_CATEGORY0+cat);for(int row=0;row<5;row++){int k=recipe_at(cat,row);assert(dashboard_hit(HUD_CRAFT,100,33+row*19)==(k<0?ACT_NONE:ACT_RECIPE_PICK0+k));}assert(dashboard_hit(HUD_CRAFT,260,180)==ACT_RECIPE_EXEC);recipe_selected=recipe_at(cat,0);dash_recipes1014(&s);}
 for(int i=0;i<4;i++)assert(dashboard_hit(HUD_PROJECT,100,33+i*24)==ACT_BUILD_PICK0+i);assert(dashboard_hit(HUD_PROJECT,260,180)==ACT_BUILD_EXEC);assert(dashboard_hit(HUD_PROJECT,20,145)==ACT_ORIENT);
 for(int i=0;i<4;i++){settings_category=i;assert(dashboard_hit(HUD_OPTIONS,20,33+i*30)==ACT_SETTINGS_CAT0+i);dash_settings1014(&s,10,18);}settings_category=0;assert(dashboard_hit(HUD_OPTIONS,200,40)==ACT_SAVE);
 game_screen=2;surv=s;for(int t=HUD_MOODLES;t<=HUD_CLOCK;t++){game_tab=t;draw_hud(30,24,24);}puts("PASS: moodle state/severity, dashboard modes, navigation, inventory rows, stable-ID Equip hotbar, mocked new pages");return 0;
}
