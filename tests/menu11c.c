#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 Survival s={0};body_init(&s.body);s.hp=s.hunger=s.thirst=s.stamina=100;s.temperature=37;
 assert(inv_add(&s,BAT));assert(inv_add(&s,AXE));assert(inv_add(&s,PACK));assert(inv_add(&s,JACKET));assert(inv_add(&s,FOOD));
 unsigned bat=inv_first(&s,BAT),axe=inv_first(&s,AXE),pack=inv_first(&s,PACK),jacket=inv_first(&s,JACKET),food=inv_first(&s,FOOD);
 assert(inv_equip_slot(&s,pack,2)&&s.pack);assert(inv_equip_slot(&s,jacket,3)&&s.jacket);assert(inv_transfer(&s,axe,1));assert(inv_equip_slot(&s,axe,1)&&s.secondary==AXE&&!s.items[inv_find(&s,axe)].in_pack);
 assert(inv_equip_slot(&s,bat,0)&&s.weapon==BAT);assert(inv_equip_slot(&s,bat,0)&&s.weapon==BAT);assert(inv_equip_slot(&s,bat,1)&&s.secondary==BAT&&!s.weapon);assert(!inv_equip_slot(&s,food,0));assert(!inv_equip_slot(&s,bat,2));assert(inv_equip_slot(&s,food,8)&&s.hot[4]==food);assert(!inv_equip_slot(&s,999999,4));
 dash_bag_single=1;assert(dashboard_hit(HUD_BAG,115,180)==ACT_INV_EQUIP);assert(dashboard_hit(HUD_BAG,270,180)==ACT_INV_INFO);assert(dashboard_hit(HUD_BAG,65,200)==ACT_TRANSFER);for(int i=0;i<6;i++)assert(dashboard_hit(HUD_BAG,i*320/6+10,225)==dash_nav_actions[i]);
 inv_modal=1;inv_modal_id=bat;for(int i=0;i<4;i++)assert(dashboard_hit(HUD_BAG,150,64+i*24)==ACT_INV_SLOT0+i);assert(dashboard_hit(HUD_BAG,150,160)==ACT_INV_HOT_PAGE);assert(dashboard_hit(HUD_BAG,30,70)==ACT_NONE);assert(dashboard_hit(HUD_BAG,280,225)==ACT_INV_MODAL_CLOSE);
 inv_modal=2;for(int i=0;i<5;i++)assert(dashboard_hit(HUD_BAG,150,64+i*24)==ACT_INV_HOT0+i);hud_palette();hud_equip_dialog(&s);inv_modal=3;hud_equip_dialog(&s);inv_modal=0;
 assert(!ui_body_art(10,30,79,110));s.xp[0]=37;dash_other(HUD_SKILLS,&s,-1,0);
 puts("PASS: stable Equip targets, backpack transfer, unsupported slots, repeat equip, hotbar selection, bottom-only navigation and original-body fallback");return 0;
}
