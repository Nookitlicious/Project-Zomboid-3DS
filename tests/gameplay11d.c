#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 static Survival s;static unsigned char g[CELLS];s.hp=s.stamina=100;s.nz=2;
 s.z[0]=(Enemy){.x=24,.y=24,.hp=3};s.z[1]=(Enemy){.x=24.5f,.y=24,.hp=3};
 assert(enemy_crowded11(&s,0,24,24,24.3f,24));assert(!enemy_crowded11(&s,0,24.3f,24,24,24));s.z[1].floor=1;assert(!enemy_crowded11(&s,0,24,24,24.3f,24));
 assert(combat_begin(&s,STRIKE_HIT,0));float fresh=s.attack;s.attack=s.strike_kind=0;s.stamina=30;s.fatigue=80;assert(combat_begin(&s,STRIKE_HIT,0)&&s.attack>fresh);
 s.occupation=1;skill_gain(&s,XP_CRAFT,100);assert(s.xp[XP_CRAFT]==125);skill_gain(&s,XP_COOK,100);assert(s.xp[XP_COOK]==100);
 assert(inv_add(&s,JACKET));s.jacket=1;assert(inv_remove(&s,inv_first(&s,JACKET))&&!s.jacket);
 assert(char_frame_index(CHAR_GUN_WALK,2,.4f)==0);assert(char_frame_index(CHAR_GUN_FIRE,2,1)==1);
 g12_new(123);ox=300;oy=100;int c=10*SIDE+10,id=c*2+1;G12Record *r=g12_get(31,11,1);assert(r);sim_grid[c]=sim_base[0][c]=DOOR_W;
 surv.nz=1;surv.z[0]=(Enemy){.x=9.5f,.y=10.5f,.hp=3};pressure_reset(&pressure19);assert(!pressure_tick(&pressure19,&surv,sim_grid,11.5f,10.5f,6));assert(pressure_tick(&pressure19,&surv,sim_grid,11.5f,10.5f,1));assert(!(sim_grid[c]&DOOR_W));W10Chunk ch={.x=31,.y=11};ch.grid[0]=DOOR_W;assert(!(g12_flags(&ch,0)&DOOR_W));assert(l15_local_edge(id,0)>=0);
 if(cat11_ready()&&recipe11_count()==2){int a=recipe11_rows[1].kind[0],b=recipe11_rows[1].kind[1],out=recipe11_rows[1].output;assert(recipe11_rows[1].keep_mask==2);assert(cat11_tools[0]>=ITEMS_BUILTIN);assert(inv_add(&s,cat11_tools[0])&&has_tool11(&s,HAMMER));memset(&s,0,sizeof s);s.hp=100;assert(inv_add(&s,a)&&!recipe11_can(&s,1));assert(inv_add(&s,b));unsigned tool=inv_first(&s,b);assert(recipe11_execute(&s,1)&&!s.bag[a]&&s.bag[out]==1&&s.bag[b]==1&&inv_find(&s,tool)>=0);}
 if(!access("actor11d.pzh",F_OK)){assert(hd1010_load("actor11d.pzh")&&hd1010_size==64&&hd1010_n==2);assert(hd1010_draw(0,0,CHAR_GUN_WALK,0,.4f,0,0,0,1,NULL));for(int j=0;j<hd1010_pages;j++)C3D_TexDelete(&hd1010_tex[j]);hd1010_pages=hd1010_n=0;}
 puts("PASS: crowd collision, fatigue recovery, occupation XP, jacket state, looping gun walk, persistent door forcing, optional kept tools and compact actor pack");return 0;
}
