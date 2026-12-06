#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 info.chunks=20;info.pages=1;
 W10Chunk *a=chunks,*b=chunks+1;a->state=b->state=2;a->x=30;b->x=31;a->y=b->y=10;
 memset(a->links,127,sizeof a->links);memset(b->links,127,sizeof b->links);
 int f=40*2+1;b->grid[40]=BLOCK_W;b->fences[f/8]|=1u<<(f%8);b->grid[50]=BLOCK_W;
 g12_new(123);ui_reset();ui_sync19(309.5,104.5);surv.nz=0;
 float x=309.5-ox,y=104.5-oy;int id=world_nearest(sim_grid,x,y);assert(id>=0&&world_edges[id]==EDGE_FENCE);assert(!step_ok(sim_grid,x,y,x+1,y));
 assert(world_nearest(sim_grid,x,y+1)==-1);assert(world_start(&queue,&surv,sim_grid,x,y,0));assert(queue.type==Q_WORLD&&queue.total>1.2f);
 float vx,vy;world_tick(&queue,&surv,sim_grid,&x,&y,.8f,0,0);world_climb_visual(&queue,&surv,sim_grid,x,y,&vx,&vy);assert(vx>0&&vy<0);assert(ox+x==309.5);
 world_tick(&queue,&surv,sim_grid,&x,&y,2,0,0);assert(!queue.type&&ox+x==310.5&&surv.stamina==76);
 surv.stamina=10;assert(world_start(&queue,&surv,sim_grid,x,y,0)&&!queue.type);surv.stamina=100;
 surv.nz=1;surv.z[0]=(Enemy){.x=x-1,.y=y,.hp=2};assert(world_start(&queue,&surv,sim_grid,x,y,0)&&!queue.type);surv.nz=0;
 assert(world_start(&queue,&surv,sim_grid,x,y,0));world_tick(&queue,&surv,sim_grid,&x,&y,1,1,0);assert(!queue.type&&ox+x==310.5);
 world_edges[id]=EDGE_WINDOW;surv.z[0]=(Enemy){.x=x-1,.y=y,.hp=2};surv.nz=1;pressure_reset(&pressure19);
 assert(!pressure_tick(&pressure19,&surv,sim_grid,x+1,y,4));assert(surv.windows[id]==WIN_CLOSED);
 assert(pressure_tick(&pressure19,&surv,sim_grid,x+1,y,1));assert(surv.windows[id]==WIN_BROKEN);l15_commit_edge(id);
 assert(!pressure_tick(&pressure19,&surv,sim_grid,x+1,y,2));assert(surv.z[0].x==x);assert(l15_local_edge(id,0)>=0);
 static W10Chunk c;c.x=32;c.y=10;c.meta[11]=4;c.meta[12]=8;c.meta[13]=12;surv.loot_rarity=2;Loot primary={.fx=1,.fy=1,.container=1};assert(loot1015_other(&c,&primary,1234)==2);
 static Survival s;body_init(&s.body);s.hp=s.stamina=100;s.nz=1;s.z[0]=(Enemy){.x=25,.y=24,.hp=4,.down=5};unsigned char g[CELLS]={0};assert(combat_begin(&s,STRIKE_STOMP,char_direction(1,1)));combat_advance(&s,g,24,24,.35f);assert(!s.strike_kind&&s.attack_anim==STRIKE_STOMP&&s.attack>0);float hp=s.z[0].hp;combat_advance(&s,g,24,24,.4f);assert(!s.attack_anim&&s.z[0].hp==hp);
 static Survival p;background24(&p,2,1u<<26,0);assert(p.xp[XP_AIM]>=150&&p.xp[XP_FITNESS]>=300);
 puts("PASS: cross-chunk fence binding, walls rejected, animated climbing, stamina and landing checks, cancellation, window damage/entry, distinct loot containers, combat recovery and starting skills");return 0;
}
