#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static int kind(const char *n){for(int i=50;i<ITEMS;i++)if(!strcmp(item_name(i),n))return i;return -1;}
int main(void){
 assert(cat111_ready());int raw=kind("Raw"),cooked=kind("Cooked"),empty=kind("Empty"),sealed=kind("Sealed"),full=kind("Full"),band=kind("Bandage"),club=kind("TestClub");assert(raw>=50&&cooked>=50&&empty>=50&&sealed>=50&&full>=50&&band>=50&&club>=50);
 g12_new(42);surv.thirst=40;surv.hunger=50;assert(inv_add(&surv,raw));unsigned id=inv_first(&surv,raw);surv.items[inv_find(&surv,id)].age=1;assert(cook_eligible111(&surv,id)&&cook_finish111(&surv,id));assert(surv.items[inv_find(&surv,id)].kind==cooked&&surv.items[inv_find(&surv,id)].age==1);
 assert(inv_add(&surv,sealed));id=inv_first(&surv,sealed);assert(q_item(&queue,&surv,id));q_tick(&queue,&surv,sim_grid,sim_base[0],0,0,10,1,0);assert(surv.bag[sealed]==1);assert(q_item(&queue,&surv,id));q_tick(&queue,&surv,sim_grid,sim_base[0],0,0,10,0,0);assert(surv.bag[sealed]==0&&surv.thirst==60&&surv.items[inv_find(&surv,id)].kind==empty);
 assert(refill_finish111(&surv,id));assert(surv.items[inv_find(&surv,id)].kind==full);surv.thirst=0;for(int j=0;j<4;j++)assert(water_sip111(&surv,id));assert(surv.items[inv_find(&surv,id)].kind==empty&&surv.thirst==45);
 body_wound(&surv.body,HAND_L,CUT,0);float wound=surv.body.part[HAND_L].cut;assert(wash_finish111(&surv)&&surv.body.part[HAND_L].cut==wound&&surv.wetness>0);assert(inv_add(&surv,band));assert(bandage_finish111(&surv,inv_first(&surv,band),HAND_L));assert(surv.body.part[HAND_L].bandage>0&&!surv.bag[band]);
 surv.fatigue=60;fatigue_tick(&surv,10,0,0,1,1);float floor=surv.fatigue;surv.fatigue=60;fatigue_tick(&surv,10,0,0,1,2);assert(surv.fatigue<floor);
 assert(u1010_take_n(300,100,0,3,2));assert(!u1010_take_n(300,100,0,3,2)&&u1010_used(300,100,0)==2);assert(u1010_take_n(300,100,0,3,1));
 assert(inv_add(&surv,club));id=inv_first(&surv,club);assert(melee_equip111(&surv,id));surv.stamina=100;surv.attack=0;surv.nz=1;surv.z[0]=(Enemy){.x=10.1f,.y=10.5f,.hp=2};sim_grid[10*SIDE+10]=BLOCK_W;melee_hit111(&surv,sim_grid,9.9f,10.5f,char_direction(1,1),cat111_melee(club));assert(surv.z[0].hp==2);sim_grid[10*SIDE+10]=0;surv.attack=0;melee_hit111(&surv,sim_grid,9.9f,10.5f,char_direction(1,1),cat111_melee(club));assert(surv.z[0].hp<2&&surv.items[inv_find(&surv,id)].age==1);
 /* Persistent destroyed door overlay and same save version. */
 ox=300;oy=100;int c=10*SIDE+10;sim_base[0][c]=sim_grid[c]=DOOR_W;assert(g12_get(31,11,1));assert(g12_destroy_door111(c*2+1));int slot=l15_local_edge(c*2+1,0);assert(slot>=0&&legacy15.edge[slot].used==3&&l15_valid(&legacy15));
 info.chunks=20;surv.nz=0;assert(g12_checkpoint("dev111.sav",310.5,110.5,0));double x,y;int dir;assert(g12_load("dev111.sav",&x,&y,&dir));assert(surv.weapon==club&&surv.items[inv_find(&surv,id)].age==1&&legacy15.edge[slot].used==3&&u1010_used(300,100,0)==3);assert(save12.version==7);
 puts("PASS: imported cooking, drink replacement/cancel, drainable water, washing, bandage, bed recovery, finite reserves, imported melee/wall guard/durability, destroyed-door and v7 save round trip");return 0;
}
