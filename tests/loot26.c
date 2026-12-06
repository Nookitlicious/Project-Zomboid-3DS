#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static W10Chunk *setup(int n,int x,int y){W10Chunk *c=chunks+n;memset(c,0,sizeof *c);c->state=2;c->x=x;c->y=y;memset(c->links,127,sizeof c->links);return c;}
static int overlay_count(void){int n=0;for(int i=0;i<L15_LOOT;i++)n+=legacy15.loot[i].used!=0;return n;}
static int rows_at(int x,int y,int z,int available){int n=0;for(int i=0;i<surv.nl;i++){Loot *l=surv.l+i;if(l->container&&l->fx+ox==x&&l->fy+oy==y&&l->floor==z&&(!available||!l->used))n++;}return n;}
int main(void){assert(CAT109_COUNT>0);info.chunks=20;g12_new(1234);surv.loot_rarity=2;
 W10Chunk *c=setup(0,30,10),*right=setup(1,31,10);c->meta[49]=4;right->meta[40]=16;right->meta[30]=16;right->grid[30]=BLOCK_SOLID;c->meta[59]=12;c->meta[139]=4; c->grid[49]=BLOCK_SOLID;c->grid[59]=BLOCK_SOLID;right->grid[40]=BLOCK_SOLID;
 g12_sync(308.5,104.5);G12Record *r=g12_get(30,10,0);assert(r&&!r->has_loot&&loot26_chunk_new(r-records));assert(loot26_count==1&&rows_at(309,104,0,0)>0&&overlay_count()==0);
 int n=surv.nl;for(int i=0;i<200;i++)loot26_near(308.5,104.5);assert(loot26_count==1&&surv.nl==n);
 unsigned rid=r-records;int p=loot26_find(loot26,rid*400+49+1);assert(p>=0&&loot26[p].key);Loot26Entry first=loot26[p];assert(first.count>0);
 // Cross-chunk fixture from a walkable side. No ground litter on empty chunk.
 g12_sync(309.5,103.5);assert(rows_at(310,103,0,0)>0&&loot26_count==2);g12_sync(311.5,104.5);assert(rows_at(310,104,0,0)>0&&loot26_count==3&&overlay_count()==0);
 // Closed edge prevents generation; opening it invalidates adjacent reach mask.
 c->grid[59]=BLOCK_SOLID|BLOCK_W;g12_sync(308.5,105.5);assert(!rows_at(309,105,0,0));sim_grid[(105-oy)*SIDE+309-ox]&=~BLOCK_W;loot26_near(308.5,105.5);assert(rows_at(309,105,0,0)>0);
 // Floor separation; same coordinates different stories are distinct.
 surv.floor=1;g12_sync(308.5,103.5);assert(rows_at(309,103,1,0)>0);assert(!rows_at(309,103,0,0));surv.floor=0;
 g12_sync(308.5,104.5);assert(loot26[p].key==first.key&&loot26[p].count==first.count&&!memcmp(loot26[p].kind,first.kind,sizeof first.kind));
 // Taken items do not respawn, even if all items are taken; empty marker remains visible.
 int taken=0;for(int i=0;i<surv.nl;i++)if(surv.l[i].fx+ox==309&&surv.l[i].fy+oy==104&&!surv.l[i].used){int k=surv.l[i].kind;int before=surv.bag[k];if(surv_collect(&surv,&surv.l[i])){assert(surv.bag[k]==before+1);taken++;}else surv.l[i].used=1;}assert(taken>0);
 g12_commit();assert(loot26[p].taken==(1u<<first.count)-1);unsigned count=loot26_count;surv.appearance25=2;assert(g12_checkpoint("loot.sav",308.5,104.5,0)&&save12.version==11);
 double x,y;int dir;g12_new(77);assert(g12_load("loot.sav",&x,&y,&dir)&&surv.appearance25==2&&loot26_count==count);g12_sync(x,y);assert(!rows_at(309,104,0,1)&&rows_at(309,104,0,0)>0);int ids[LMAX];assert(container_list(&surv,sim_grid,x-ox,y-oy,ids)>0);
 // Player storage in an emptied container remains in the independent overlay.
 unsigned stored=inv_first(&surv,CLOTH);assert(stored&&l15_drop(stored,x-ox,y-oy,1,309-ox,104-oy));assert(overlay_count()==1&&rows_at(309,104,0,1)==1);g12_sync(x,y);assert(rows_at(309,104,0,1)==1);assert(g12_checkpoint("stored.sav",x,y,0));g12_new(88);assert(g12_load("stored.sav",&x,&y,&dir));g12_sync(x,y);assert(rows_at(309,104,0,1)==1&&overlay_count()==1);
 // Old explored chunks remain untouched; no new loot inserted into them.
 g12_new(42);r=g12_get(30,10,1);r->has_loot=1;r->loot=(Loot){.x=8,.y=4,.fx=9,.fy=4,.container=1,.kind=CLOTH,.used=1};assert(g12_checkpoint("old.sav",308.5,104.5,0)&&save12.version==7);g12_new(43);assert(g12_load("old.sav",&x,&y,&dir));g12_sync(x,y);assert(!loot26_chunk_new(r-records)&&!rows_at(309,104,0,1));
 // Rarity statistically ordered; seeded results reproducible.
 unsigned a=9,b=9,d=9,rare=0,normal=0,rich=0;for(int i=0;i<5000;i++){rare+=loot26_rolls(&a,0);normal+=loot26_rolls(&b,1);rich+=loot26_rolls(&d,2);}assert(rare<normal&&normal<rich);
 // Explicit history cap: existing records still accessible, new ones rejected.
 unsigned savedcount=loot26_count;loot26_count=LOOT26_CAP*3/4;assert(loot26_generate(r-records,399,1)==-1);loot26_count=savedcount;
 // Corrupt new extension rejected, currently loaded world remains untouched.
 FILE *f=fopen("loot.sav","r+b");assert(f);assert(!fseek(f,-1,SEEK_END));int q=fgetc(f);assert(!fseek(f,-1,SEEK_END));fputc(q^1,f);fclose(f);unsigned seed=game_seed;assert(!g12_load("loot.sav",&x,&y,&dir)&&game_seed==seed);
 puts("PASS: lazy adjacent containers, cross-chunk access, closed edge and floor guards, stable results, empty containers, no reroll, rarity, old save migration, v11 CRC, no drop overlay use");return 0;}
