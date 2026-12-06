#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 for(int i=0;i<6;i++)assert(frontend_menu_hit252(50,MENU_ROW_Y+i*MENU_ROW_STEP+4)==i);
 for(int i=0;i<JOB_COUNT;i++)assert(creation_job_page252(i)+creation_job_hit252(20,34+(i%6)*25)==i);
 for(int i=0;i<TRAIT_COUNT-1;i++)assert(creation_trait_page252(i)+creation_trait_row252(20,50+(i%6)*23)==i);
 assert(dashboard_hit(HUD_STATUS,10,220)==ACT_BAG);assert(dashboard_hit(HUD_STATUS,65,220)==ACT_HEALTH);
 assert(dashboard_hit(HUD_VIEW,10,90)==ACT_ZOOM_OUT);assert(dashboard_hit(HUD_VIEW,250,90)==ACT_ZOOM_IN);
 assert(dashboard_hit(HUD_BAG,10,34)==ACT_MAIN_TAB26);assert(dashboard_hit(HUD_BAG,90,34)==ACT_PACK_TAB26);
 assert(dashboard_hit(HUD_BAG,90,135)==ACT_SEARCH);assert(dashboard_hit(HUD_BAG,250,135)==ACT_MULTI);
 hud_health_view=1;assert(dashboard_hit(HUD_HEALTH,160,107)==ACT_PART_TREAT);hud_health_view=0;settings_category=1;assert(dashboard_hit(HUD_OPTIONS,170,80)==ACT_PERFORMANCE);settings_category=0;
 info.chunks=4;W10Chunk *c=&chunks[0];c->state=2;c->x=30;c->y=10;memset(c->grid,0,sizeof c->grid);memset(c->links,127,sizeof c->links);g12_new(12345);g12_sync(302.5,102.5);ui_reset();
 assert(inv_add(&surv,PACK));equip_pack(&surv);assert(surv.pack);unsigned item=inv_first(&surv,FOOD);assert(item);assert(q_start(&queue,&surv,Q_TRANSFER,1,item));q_tick(&queue,&surv,sim_grid,sim_base[0],24.5,24.5,2,0,0);assert(surv.items[inv_find(&surv,item)].in_pack);assert(!queue.type);
 inv.storage=1;strcpy(inv.search,item_name(FOOD));assert(ui_inv_count(&inv,&surv)==1);assert(surv.items[ui_inv_at(&inv,&surv,0)].id==item);
 assert(q_start(&queue,&surv,Q_TRANSFER,0,item));q_tick(&queue,&surv,sim_grid,sim_base[0],24.5,24.5,2,0,0);assert(!surv.items[inv_find(&surv,item)].in_pack);
 int before=surv.bag[CLOTH];assert(q_start(&queue,&surv,Q_CRAFT,CLOTH,inv_first(&surv,CLOTH)));q_tick(&queue,&surv,sim_grid,sim_base[0],24.5,24.5,5,0,0);assert(surv.bag[CLOTH]<before&&surv.bag[MED]>0);
 for(int t=0;t<HUD_TABS;t++){game_screen=2;game_tab=t;draw_hud(30,302.5,102.5);}for(int t=0;t<4;t++){game_screen=1;create_page=t;draw_hud(30,302.5,102.5);}puts("PASS: original menu/creation hit regions, dashboard navigation, inventory search, timed backpack transfers, bandage crafting, mocked UI draw");return 0;
}
