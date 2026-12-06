#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 assert(TRAIT_COUNT==32&&JOB_COUNT==22);
 assert(trait1011_valid(1u<<31));assert(!trait1011_valid((1u<<31)|(1u<<30)));assert(!trait1011_valid((1u<<1)|(1u<<26)));assert(!trait1011_valid((1u<<6)|(1u<<28)));assert(trait_toggle(1u<<27,26)==(1u<<27));
 static Survival s;memset(sim_grid,0,sizeof sim_grid);s.hp=s.hunger=s.thirst=s.stamina=100;s.traits=1u<<26;assert(fatigue_speed(&s)>1);surv_tick(&s,sim_grid,24,24,1,1);assert(fabsf(s.stamina-93.5f)<.01f);s.traits=1u<<27;s.stamina=100;surv_tick(&s,sim_grid,24,24,1,1);assert(fabsf(s.stamina-89.f)<.01f);
 info.chunks=20;W10Chunk *c=&chunks[0];c->state=2;c->x=30;c->y=10;memset(c->grid,0,sizeof c->grid);memset(c->links,127,sizeof c->links);trait_mask=1u<<31;g12_new(12345);g12_sync(302.5,102.5);assert(g12_checkpoint("newtrait.sav",302.5,102.5,4));trait_mask=0;g12_new(7);double x,y;int d;assert(g12_load("newtrait.sav",&x,&y,&d));assert(surv.traits==(1u<<31));
 if(CAT109_COUNT){assert(CAT109_COUNT==2);assert(icon12_load("icons1012.pzi"));assert(icon12_pages==1);assert(icon12_slots[0]!=icon12_slots[1]);assert(icon12_draw(ITEMS_BUILTIN,0,0,0,1));icon12_free();assert(!icon12_pages);FILE *f=fopen("icons1012.pzi","r+b");assert(f);assert(!fseek(f,8,SEEK_SET));int k=fgetc(f);assert(k>=0);assert(!fseek(f,8,SEEK_SET));fputc(k^1,f);fclose(f);assert(!icon12_load("icons1012.pzi"));assert(!icon12_pages);}
 else assert(!icon12_load("icons1012.pzi"));
 puts("PASS: new trait conflict, high-bit save/load, stamina effects, original icon runtime mapping and wrong-registry rejection");return 0;
}
