#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 static Survival s;TimedAction q={0};static unsigned char g[CELLS*4];body_init(&s.body);s.hp=s.stamina=100;
 assert(inv_add(&s,CLOTH));unsigned cloth=inv_first(&s,CLOTH);assert(bandage_count111(&s)==1&&bandage_pick111(&s)==cloth&&!strcmp(ui_action(&s,cloth),"Bandage"));assert(!q_item(&q,&s,cloth)&&s.bag[CLOTH]==1);
 body_wound(&s.body,HAND_L,CUT,99);assert(q_item(&q,&s,cloth)&&q.type==Q_BANDAGE&&q.target==HAND_L);q_tick(&q,&s,g,g,5.5,5.5,10,0,0);assert(!s.bag[CLOTH]&&s.body.part[HAND_L].bandage>0);
 assert(inv_add(&s,CLOTH));assert(!bandage_finish111(&s,inv_first(&s,CLOTH),HAND_L)&&s.bag[CLOTH]==1);body_wound(&s.body,HAND_R,SCRATCH,99);assert(bandage_finish111(&s,bandage_pick111(&s),HAND_R));
 assert(inv_add(&s,CLOTH));craft_bandage(&s);assert(!s.bag[CLOTH]&&s.bag[MED]==1);
 memset(&s,0,sizeof s);body_init(&s.body);s.hp=s.stamina=100;int id=(5*SIDE+6)*2+1;g[id/2]=BLOCK_W;float x=5.5,y=5.5;
 assert(world_nearest(g,x,y)<0&&!step_ok(g,x,y,6.5,y));world_edges[id]=EDGE_TALL_FENCE;assert(world_nearest(g,x,y)==id&&world_climb_cost(&s,id)==36&&world_start(&q,&s,g,x,y,0)&&q.total>2);world_tick(&q,&s,g,&x,&y,5,0,0);assert(x==6.5f&&y==5.5f&&s.stamina==64);
 assert(world_start(&q,&s,g,x,y,0));world_tick(&q,&s,g,&x,&y,5,0,0);assert(x==5.5f&&s.stamina==28);
 assert(world_start(&q,&s,g,x,y,0)&&!q.type&&x==5.5f);s.stamina=100;g[id/2]|=BLOCK_SOLID;assert(!world_start(&q,&s,g,x,y,0));g[id/2]=DOOR_W|BLOCK_W;assert(!world_start(&q,&s,g,x,y,0));g[id/2]=BLOCK_W;world_edges[id]=EDGE_FENCE;assert(world_start(&q,&s,g,x,y,0)&&q.total==1.8f);q_cancel(&q,&s);
 puts("PASS: cloth inventory and health treatment, no wasted cloth, crafting retained, tall fence both directions, exhaustion, blocked landing, doors and ordinary walls rejected, low fence retained");return 0;
}
