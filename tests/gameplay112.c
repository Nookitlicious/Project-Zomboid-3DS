#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static int kind(const char *n){for(int i=50;i<ITEMS;i++)if(!strcmp(item_name(i),n))return i;return -1;}
int main(void){
 int a=kind("SmallBag"),b=kind("BigBag"),h=kind("Handbag");assert(a>=50&&b>=50&&h>=50);assert(cat112_pack(a)&&cat112_pack(b)&&!cat112_pack(h));g12_new(22);
 assert(inv_add(&surv,a)&&inv_add(&surv,b));unsigned ia=inv_first(&surv,a),ib=inv_first(&surv,b);assert(inv_equip_slot(&surv,ia,2));assert(surv.pack==a+1&&storage_cap112(&surv,1)==8);assert(inv_add_to(&surv,FOOD,1));float w=storage_weight(&surv,0)+storage_weight(&surv,1)*.5f;assert(fabsf(inv_weight(&surv)-w)<.001f);assert(!inv_equip_slot(&surv,ib,2)&&!inv_remove(&surv,ia)&&!place_item(&surv,ia,1,1,0,0,0));assert(!inv_transfer(&surv,ib,1));assert(inv_transfer(&surv,surv.items[surv.item_count-1].id,0));assert(inv_equip_slot(&surv,ib,2)&&storage_cap112(&surv,1)==25);assert(inv_add_to(&surv,FOOD,1));info.chunks=20;assert(g12_checkpoint("newpack.sav",300.5,100.5,0));double x,y;int dir;assert(g12_load("newpack.sav",&x,&y,&dir));assert(surv.pack==b+1&&storage_cap112(&surv,1)==25&&inv_count(&surv,1)==1);
 W10Chunk *c=chunks;c->n=1;c->tiles[0]=(W10Tile){.x=2,.y=3,.flags=1};assert(!spawn112_tile(c,2,3));c->meta[32]=1;assert(spawn112_tile(c,2,3));c->grid[32]=4;assert(!spawn112_tile(c,2,3));c->grid[32]=0;c->meta[32]=5;assert(!spawn112_tile(c,2,3));c->meta[32]=1;c->tiles[0].flags=17;assert(!spawn112_tile(c,2,3));
 info=(W10Info){.x=1,.y=2,.pages=1,.chunks=1};FILE *f=fopen("spawns.txt","w");assert(f);fputs("PZSPAWN1 1 2 1 1\n0 2 2\n0 1 2\n0 3 2\n",f);fclose(f);assert(spawn1010_read("spawns.txt",&info)==3);for(int i=0;i<50;i++){assert(spawn112_pick("world/",i%2,i,&info,&x,&y));assert(x==1.5&&y==2.5);}assert(!spawn112_pick("world/",2,0,&info,&x,&y));assert(!spawn112_pick("missing/",0,0,&info,&x,&y));
 Loot l={.x=1,.y=2,.kind=a};visible[2*SIDE+1]=1;assert(ground112_visible(&l,0));l.container=1;assert(!ground112_visible(&l,0));l.container=0;l.floor=1;assert(!ground112_visible(&l,0));l.floor=0;visible[2*SIDE+1]=0;assert(!ground112_visible(&l,0));puts("PASS: imported backpack capacities, reduction, transfer/drop protection, v7 reload; indoor-only verified spawn and no fallback; floor/visibility/container ground art guards");return 0;
}
