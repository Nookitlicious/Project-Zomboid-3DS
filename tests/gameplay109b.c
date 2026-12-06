#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static void touchfile(const char *p){FILE *f=fopen(p,"wb");assert(f);fputs("save",f);fclose(f);}
int main(void){
 assert(death109b_hit(160,70)==0&&death109b_hit(160,120)==1&&death109b_hit(160,170)==2&&death109b_hit(5,70)==-1);
 assert(delete109b_hit(85,165)==0&&delete109b_hit(235,165)==1);
 touchfile("slot.sav");touchfile("slot.sav.bak");touchfile("slot.sav.tmp");touchfile("other.sav");touchfile("slot.sav.deleted-001");
 assert(archive_slot109b("slot.sav")==1);assert(!death109b_exists("slot.sav")&&!death109b_exists("slot.sav.bak")&&!death109b_exists("slot.sav.tmp"));assert(death109b_exists("slot.sav.deleted-002")==1&&death109b_exists("slot.sav.bak.deleted-002")==1&&death109b_exists("slot.sav.tmp.deleted-002")==1&&death109b_exists("other.sav")==1);assert(archive_slot109b("slot.sav")==0);
 touchfile("blocked.sav");assert(!mkdir("blocked.sav.bak",0700));assert(archive_slot109b("blocked.sav")==0&&death109b_exists("blocked.sav")==1);
 // Random but strictly category-bound, including imported candidates.
 for(int k=1;k<=6;k++){unsigned a=1234,b=a;int first=-1,varied=0;for(int i=0;i<1000;i++){int x=l15_weighted_loot(&a,k),y=l15_weighted_loot(&b,k);assert(x==y&&x>=0&&x<ITEMS);if(x<ITEMS_BUILTIN)assert(loot109b_allowed(k,x));else{int found=0;for(int j=0;j<cat109_bucket_len[k-1];j++)found|=cat109_bucket[cat109_bucket_start[k-1]+j]==x-ITEMS_BUILTIN;assert(found);}if(first<0)first=x;else varied|=first!=x;}assert(varied);}
 // Roof overhang farther than legacy group lookup, and ambiguous nearest buildings.
 for(int i=0;i<CELLS;i++)building_group[i]=-1;building_group[10*SIDE+10]=1;assert(roof_group_find109b(14,10)==1);building_group[10*SIDE+18]=2;assert(roof_group_find109b(14,10)==-1);assert(roof_group_find109b(17,10)==2);
 // New survivor stays in the existing seeded world and retains old loot on ground.
 info.chunks=25;info.pages=1;for(int i=0;i<25;i++){W10Chunk *c=chunks+i;c->state=2;c->x=28+i%5;c->y=8+i/5;memset(c->grid,0,sizeof c->grid);memset(c->links,127,sizeof c->links);c->n=100;for(int j=0;j<100;j++){c->meta[j]=1;c->tiles[j]=(W10Tile){.x=j%10,.y=j/10,.flags=1};}}
 double px=305.5,py=105.5;int dir=4;g12_new(71);g12_sync(px,py);surv.dead=1;surv.hp=0;surv.time=500;surv.kills=5;surv.life_kills=2;assert(inv_add(&surv,CRISPS));int previous_count=surv.item_count;unsigned prev_records=record_count;assert(respawn109b(&px,&py));assert(!surv.dead&&surv.hp==100&&surv.time==500&&surv.life_start==500&&surv.kills==5&&surv.life_kills==5&&game_seed==71&&record_count==prev_records);int drops=0;for(int i=0;i<L15_LOOT;i++)drops+=legacy15.loot[i].used;assert(drops==previous_count);assert(g12_checkpoint("respawn.sav",px,py,dir));g12_new(99);assert(g12_load("respawn.sav",&px,&py,&dir)&&game_seed==71&&surv.life_start==500&&surv.life_kills==5);drops=0;for(int i=0;i<L15_LOOT;i++)drops+=legacy15.loot[i].used;assert(drops==previous_count);
 puts("PASS: death screen hit regions, recoverable slot deletion and failure guard, deterministic category loot, roof overhang grouping, same-world respawn and saved dropped items");return 0;
}
