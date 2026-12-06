#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
#include "item27_ids.h"
static int find_recipe(int out){for(int i=0;i<recipe11_count();i++)if(recipe11_at(i)->output==out)return i;return -1;}
int main(void){assert(cat27_ready());assert(!cat27_permitted(TEST_NORMALTIRE1)&&!cat27_permitted(TEST_ENGINEPARTS)&&!cat27_permitted(TEST_BRAKE3)&&cat27_permitted(TEST_GASCAN));
 unsigned rng=91;int seen[ITEMS]={0};for(int b=1;b<=6;b++)for(int i=0;i<25000;i++){int k=l15_weighted_loot(&rng,b);assert(k>=0&&k<ITEMS&&cat27_permitted(k));seen[k]=1;}
 assert(seen[TEST_GASCAN]&&seen[TEST_UNIQUETOOL]&&seen[TEST_TESTROUND]);assert(!seen[TEST_NORMALTIRE1]&&!seen[TEST_ENGINEPARTS]&&!seen[TEST_BRAKE3]);
 for(int i=0;i<10000;i++){int k=corpse11_pool(2,&rng,CLOTH);assert(cat27_permitted(k));}
 memset(&surv,0,sizeof surv);surv.hp=100;for(int i=0;i<3;i++)assert(inv_add(&surv,TEST_PLANK));assert(inv_add(&surv,TEST_NAILS)&&inv_add(&surv,TEST_HAMMER));assert(material27_count(&surv,PLANK)==3&&material27_count(&surv,NAILS)==1&&has_tool11(&surv,HAMMER));
 static unsigned char g[CELLS],orig[CELLS],surfaces[CELLS];static int rooms[CELLS];for(int i=0;i<CELLS;i++){rooms[i]=-1;surfaces[i]=1;}TimedAction q={0};assert(project_start(&q,&surv,g,orig,rooms,surfaces,3.5,3.5,PROJ_WALL,0,0));assert(project_tick(&q,&surv,g,orig,rooms,surfaces,3.5,3.5,5,0)==PROJ_WALL);assert(!surv.bag[TEST_PLANK]&&!surv.bag[TEST_NAILS]&&surv.bag[TEST_HAMMER]==1);
 assert(inv_add(&surv,TEST_SEED)&&material27_count(&surv,SEEDS)==1&&material27_remove(&surv,SEEDS)&&!surv.bag[TEST_SEED]);
 memset(&surv,0,sizeof surv);surv.hp=100;int r=find_recipe(TEST_TESTROUND);assert(r>=0&&recipe11_at(r)->count==50);assert(inv_add(&surv,TEST_AMMOBOX));assert(recipe11_execute(&surv,r)&&surv.bag[TEST_TESTROUND]==50&&!surv.bag[TEST_AMMOBOX]);
 memset(&surv,0,sizeof surv);surv.hp=100;r=find_recipe(TEST_FOODPRODUCT);assert(r>=0&&inv_add(&surv,TEST_FRUIT)&&inv_add(&surv,TEST_MATERIALA));surv.items[inv_find(&surv,inv_first(&surv,TEST_FRUIT))].age=3;assert(recipe11_execute(&surv,r));assert(fabsf(surv.items[inv_find(&surv,inv_first(&surv,TEST_FOODPRODUCT))].age-6)<.001f);assert(inv_add(&surv,TEST_FRUIT)&&inv_add(&surv,TEST_MATERIALA));surv.items[inv_find(&surv,inv_first(&surv,TEST_FRUIT))].age=4;assert(!recipe11_can(&surv,r)&&!recipe11_execute(&surv,r)&&surv.bag[TEST_FRUIT]==1&&surv.bag[TEST_MATERIALA]==1);assert(find_recipe(TEST_BRAKE3)<0);
 // Actual magazine item has persistent round count; no ammunition duplication on eject.
 memset(&surv,0,sizeof surv);surv.hp=100;assert(inv_add(&surv,TEST_DETACHGUN));for(int i=0;i<5;i++)assert(inv_add(&surv,TEST_TESTROUND));assert(gun12_equip(&surv,inv_first(&surv,TEST_DETACHGUN),0));assert(!gun12_load(&surv)&&surv.bag[TEST_TESTROUND]==5);assert(inv_add(&surv,TEST_DETACHMAG));unsigned mag=inv_first(&surv,TEST_DETACHMAG);assert(mag27_service(&surv,mag)==5&&surv.bag[TEST_TESTROUND]==0&&gun27_can_load(&surv));assert(gun12_load(&surv)==5&&surv.rounds==5);assert(!inv_remove(&surv,mag)&&!mag27_service(&surv,mag));assert(gun27_fire_round(&surv)&&surv.rounds==4&&surv.items[inv_find(&surv,mag)].age==4);assert(gun12_unload(&surv)==4&&surv.rounds==0&&surv.bag[TEST_TESTROUND]==0);assert(gun12_load(&surv)==4&&gun12_unload(&surv)==4);assert(mag27_service(&surv,mag)==4&&surv.bag[TEST_TESTROUND]==4&&surv.items[inv_find(&surv,mag)].age==0);
 // Save and load an inserted magazine, preserving round count and selected gun.
 info.chunks=20;g12_new(47);assert(inv_add(&surv,TEST_DETACHGUN)&&inv_add(&surv,TEST_DETACHMAG));for(int i=0;i<5;i++)assert(inv_add(&surv,TEST_TESTROUND));assert(gun12_equip(&surv,inv_first(&surv,TEST_DETACHGUN),0)&&gun12_load(&surv)==5&&gun27_fire_round(&surv));assert(g12_checkpoint("mag.sav",300.5,100.5,0));g12_new(48);double x,y;int d;assert(g12_load("mag.sav",&x,&y,&d)&&surv.rounds==4&&gun27_mag_index(&surv)>=0&&surv.items[gun27_mag_index(&surv)].age==4);assert(gun12_unload(&surv)==4&&mag27_service(&surv,inv_first(&surv,TEST_DETACHMAG))==4&&surv.bag[TEST_TESTROUND]==4);
 puts("PASS: magazine required, loading, firing, ejection, no duplication, save/reload");
 puts("PASS: sampled expanded container/corpse loot, vehicle rejection, rare fallback reachability, original material construction, retained tools, 50-round recipe, freshness inheritance and rotten-food rejection");return 0;}
