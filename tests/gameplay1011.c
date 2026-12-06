#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 assert(JOB_COUNT==22&&TRAIT_COUNT>=26);assert(!trait1011_valid(1u));assert(!trait1011_valid((1u<<8)|(1u<<9)));assert(!trait1011_valid((1u<<20)|(1u<<21)));assert(trait_toggle(1u<<8,9)==(1u<<8));assert(trait_toggle(1u<<8,8)==0);
 assert(creation_valid(0,(1u<<8)|(1u<<11)));assert(!creation_valid(0,(1u<<6)|(1u<<8)));assert(!creation_valid(22,0));
 for(int j=0;j<JOB_COUNT;j++){static Survival preview;memset(&preview,0,sizeof preview);background24(&preview,j,0,0);assert(preview.occupation==j);assert(*occupation_name(j));}
 for(int i=1;i<TRAIT_COUNT;i++){assert(*trait_name(i)&&*trait_effect(i));assert(trait1011_valid(1u<<i));}
 info.chunks=20;W10Chunk *c=&chunks[0];c->state=2;c->x=30;c->y=10;memset(c->grid,0,sizeof c->grid);memset(c->links,127,sizeof c->links);c->meta[49]=4;job_pick=10;trait_mask=(1u<<9)|(1u<<12)|(1u<<16);g12_new(12345);g12_sync(302.5,102.5);assert(surv.occupation==10&&surv.traits==trait_mask);surv.nz=0;
 float initial=surv.thirst;surv_tick(&surv,sim_grid,24.5,24.5,1,0);assert(fabsf(initial-surv.thirst-clock12_delta(1)*.36f*1.5f)<.001f);
 TimedAction q={0};assert(q_start(&q,&surv,Q_TRANSFER,1,inv_first(&surv,FOOD)));float fast=q.total;memset(&q,0,sizeof q);surv.traits=1u<<17;assert(q_start(&q,&surv,Q_TRANSFER,1,inv_first(&surv,FOOD)));assert(q.total>fast);surv.traits=trait_mask;
 int extra=0;for(int i=0;i<L15_LOOT;i++)extra+=legacy15.loot[i].used;assert(extra==1);G12Record *r=g12_get(30,10,0);assert(r&&r->has_loot);assert(g12_seed(c,302.5,102.5)==r);int again=0;for(int i=0;i<L15_LOOT;i++)again+=legacy15.loot[i].used;assert(again==extra);
 assert(g12_checkpoint("expanded.sav",302.5,102.5,4));double px=0,py=0;int dir=0;job_pick=0;trait_mask=0;g12_new(7);assert(g12_load("expanded.sav",&px,&py,&dir));assert(surv.occupation==10&&surv.traits==((1u<<9)|(1u<<12)|(1u<<16)));g12_sync(px,py);again=0;for(int i=0;i<L15_LOOT;i++)again+=legacy15.loot[i].used;assert(again==extra);
 int removed=-1;for(int i=0;i<surv.nl;i++)if(loot_ids[i]<0){removed=-loot_ids[i]-1;surv.l[i].used=1;break;}assert(removed>=0);g12_sync(px,py);assert(!legacy15.loot[removed].used);assert(g12_seed(c,px,py)==g12_get(30,10,0));assert(!legacy15.loot[removed].used);
 memset(legacy15.loot,0,sizeof legacy15.loot);for(int i=0;i<L15_LOOT/2;i++)legacy15.loot[i].used=1;assert(!loot1011_extra(c,&r->loot,123,2));
 assert(dashboard_hit(HUD_CONTEXT,40,150)==ACT_SLEEP&&dashboard_hit(HUD_CONTEXT,240,150)==ACT_AIM);assert(action1011_sound(Q_EAT)==SND_EAT&&action1011_sound(Q_DRINK)==SND_DRINK&&action1011_sound(Q_STAIRS)<0);
 for(int i=0;i<JOB_COUNT;i++){game_screen=1;create_page=1;create_focus=i;draw_hud(30,px,py);}for(int i=0;i<TRAIT_COUNT-1;i++){create_page=2;create_focus=i;draw_hud(30,px,py);}
 puts("PASS: expanded jobs/traits, conflict and points checks, actual hunger/thirst/transfer effects, persistent extra loot, unchanged ID save reload, paged HUD, action sound mapping");return 0;
}
