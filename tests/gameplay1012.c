#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 int p=trait12_count(0,0),n=trait12_count(0,1);assert(p+n==TRAIT_COUNT-1);
 for(int i=0;i<p;i++)assert(trait_cost(trait12_at(0,0,i))>0);
 for(int i=0;i<n;i++)assert(trait_cost(trait12_at(0,1,i))<0);
 unsigned mask=(1u<<8)|(1u<<11);assert(trait12_count(mask,2)==2&&trait12_at(mask,2,0)==8&&trait12_at(mask,2,1)==11);
 assert(!stereo12_strength(1,1,1,50,6000000,29));stereo12_enabled=1;
 assert(stereo12_strength(.6,1,1,50,6000000,29)>.59);assert(!stereo12_strength(0,1,1,50,6000000,29));assert(!stereo12_strength(1,1,1,1200,6000000,29));assert(!stereo12_strength(1,1,1,50,3000000,29));assert(!stereo12_strength(1,1,1,50,6000000,20));stereo12_eye=1;float a=stereo12_delta(5,3,1);stereo12_eye=-1;assert(a>0&&a==-stereo12_delta(5,3,1));
 static Survival s;memset(sim_grid,0,sizeof sim_grid);s.stamina=100;s.hp=100;s.nz=2;s.z[0]=(Enemy){.x=25.0f,.y=24,.hp=3,.down=5};s.z[1]=(Enemy){.x=23,.y=24,.hp=3,.down=5};int dir=char_direction(1,1);assert(combat_target_direction(&s,sim_grid,24,24,1,1.95f,dir)==0);assert(combat_begin(&s,STRIKE_STOMP,dir));combat_advance(&s,sim_grid,24,24,.35f);assert(s.z[0].hp<3&&s.z[1].hp==3&&s.stamina==92);combat_advance(&s,sim_grid,24,24,.5f);assert(combat_begin(&s,STRIKE_STOMP,dir));combat_advance(&s,sim_grid,24,24,.35f);assert(s.z[0].hp<=1&&s.z[1].hp==3);
 info.chunks=20;W10Chunk *c=&chunks[0];c->state=2;c->x=30;c->y=10;memset(c->grid,0,sizeof c->grid);memset(c->links,127,sizeof c->links);g12_new(12345);g12_sync(302.5,102.5);int id=(24*SIDE+25)*2+1;sim_meta[0][id/2]=1;sim_meta[0][id/2-1]=0;assert(lock12_exterior(id,0));int found=0;for(unsigned seed=1;seed<1000;seed++){game_seed=seed;if(lock12_initial(id,0,0)){found=1;break;}}assert(found);lock12_unlock(id);assert(!lock12_initial(id,0,0));assert(l15_local_edge(id,0)>=0);assert(legacy15.edge[l15_local_edge(id,0)].used==2);
 puts("PASS: trait tabs, chosen IDs, stereo guard and symmetry, directional repeated stomps, exterior lock persistence marker");return 0;
}
