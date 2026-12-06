#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static void setup_door(int hard){
 g12_new(123);ox=300;oy=100;memset(sim_grid,BLOCK_SOLID,sizeof sim_grid);memset(sim_base[0],BLOCK_SOLID,sizeof sim_base[0]);
 for(int x=7;x<=13;x++)sim_grid[10*SIDE+x]=sim_base[0][10*SIDE+x]=0;
 int c=10*SIDE+10;sim_grid[c]=sim_base[0][c]=DOOR_W|(hard?BLOCK_W:0);assert(g12_get(31,11,1));
 surv.hp=surv.hunger=surv.thirst=surv.stamina=100;surv.nz=1;surv.floor=0;surv.z[0]=(Enemy){.x=7.5f,.y=10.5f,.home_x=7.5f,.home_y=10.5f,.hp=3};surv.nav_timer=0;pressure_reset(&pressure19);surv_notice_radius=10;
}
int main(void){
 for(int a=0;a<8;a++)for(unsigned r=0;r<1000;r++){int f=a/4,o=a%4;creation_random11e(&f,&o,r);assert(f>=0&&f<=1&&o>=0&&o<=3&&(f*4+o)!=a);}
 assert(creation_random_hit11e(10,103)&&creation_random_hit11e(310,120)&&!creation_random_hit11e(310,121)&&!creation_random_hit11e(7,110));
 int c=10*SIDE+10;setup_door(0);int opened=0;for(int t=0;t<500;t++){surv_tick(&surv,sim_grid,12.5f,10.5f,.025f,0);if(pressure_tick(&pressure19,&surv,sim_grid,12.5f,10.5f,.025f)){opened=1;break;}}
 assert(opened&&!(sim_grid[c]&DOOR_W));W10Chunk ch={.x=31,.y=11};ch.grid[0]=DOOR_W;assert(!(g12_flags(&ch,0)&DOOR_W));assert(l15_local_edge(c*2+1,0)>=0);
 for(int t=0;t<80;t++)surv_tick(&surv,sim_grid,12.5f,10.5f,.025f,0);assert(surv.z[0].x>10);
 setup_door(1);for(int t=0;t<500;t++){surv_tick(&surv,sim_grid,12.5f,10.5f,.025f,0);assert(!pressure_tick(&pressure19,&surv,sim_grid,12.5f,10.5f,.025f));}assert(sim_grid[c]&(DOOR_W|BLOCK_W));assert(!g12_force_door11(c*2+1));
 puts("PASS: live zombie navigation approaches blocked door, pressure opens persistently, crosses entrance, hard walls protected; 8000 randomization transitions and touch bounds");return 0;
}
