#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 info=(W10Info){309,104,1,20}; W10Chunk *a=chunks,*b=chunks+1;
 a->state=b->state=2;a->x=30;a->y=10;b->x=31;b->y=10;
 memset(a->links,127,sizeof a->links);memset(b->links,127,sizeof b->links);
 double px=309.5,py=104.5;g12_new(555);ui_reset();a->meta[49]=3;b->grid[40]=BLOCK_W;
 ui_sync19(px,py);g12_visibility(px,py,0);assert(indoor);assert(!visible[24*SIDE+25]);
 assert(world_scene_shade1010(0,1,0,1)==1.f);assert(world_scene_shade1010(1,0,0,1)==0.f);assert(world_scene_shade1010(0,1,0,0)<1.f);
 assert(world_exterior_conceal1010(0,1,0,0));assert(!world_exterior_conceal1010(VIEW_FLOOR,1,0,0));assert(!world_exterior_conceal1010(VIEW_WALL,1,0,0));
 // Verify actual draw collection hides unseen exterior decorations, but keeps floor black.
 b->n=2;b->tiles[0]=(W10Tile){.x=0,.y=4,.flags=VIEW_FLOOR,.page=0,.w=64,.h=32};b->tiles[1]=(W10Tile){.x=0,.y=4,.flags=0,.page=0,.w=32,.h=64};
 game_screen=2;collect(px,py,1.f);int ground=0,decor=0;for(unsigned j=0;j<draw_n;j++)if(draw_list[j].x==310&&draw_list[j].y==104){if(draw_list[j].t->flags&VIEW_FLOOR){assert(draw_list[j].shade==1.f);ground++;}else decor++;}assert(ground==1&&decor==0);
 b->meta[40]=64;ui_sync19(px,py);g12_visibility(px,py,0);assert(visible[24*SIDE+25]);collect(px,py,1.f);decor=0;for(unsigned j=0;j<draw_n;j++)if(draw_list[j].x==310&&draw_list[j].y==104&&!(draw_list[j].t->flags&VIEW_FLOOR))decor++;assert(decor==1);
 // Inventory action must refill the actual selected instance, including backpack.
 assert(inv_add(&surv,EMPTY_BOTTLE));unsigned id=inv_first(&surv,EMPTY_BOTTLE);assert(use_item1010(px,py,id));assert(queue.type==Q_FIXTURE&&queue.total>0&&surv.items[inv_find(&surv,id)].kind==EMPTY_BOTTLE);water1010_tick(px,py,2.f,0);assert(surv.items[inv_find(&surv,id)].kind==WATER);
 assert(inv_add(&surv,PACK));surv.pack=1;assert(inv_add_to(&surv,EMPTY_BOTTLE,1));unsigned bag=surv.items[surv.item_count-1].id;assert(use_item1010(px,py,bag));water1010_tick(px,py,2.f,0);assert(surv.items[inv_find(&surv,bag)].kind==WATER&&surv.items[inv_find(&surv,bag)].in_pack==1);
 assert(!g109_water_use(px,py,1,bag));assert(inv_add(&surv,EMPTY_BOTTLE));id=inv_first(&surv,EMPTY_BOTTLE);a->meta[49]=1;ui_sync19(px,py);assert(!use_item1010(px,py,id));assert(surv.items[inv_find(&surv,id)].kind==EMPTY_BOTTLE);
 a->meta[49]=3;ui_sync19(px,py);surv.thirst=20;assert(water1010_start(px,py,0,0));water1010_tick(px,py,.5f,0);assert(queue.type==Q_FIXTURE&&surv.thirst>20&&surv.thirst<55);float hydrated=surv.thirst;water1010_tick(px,py,.5f,1);assert(!queue.type&&surv.thirst==hydrated);
 assert(use_item1010(px,py,id));water1010_tick(px,py,.5f,1);assert(!queue.type&&surv.items[inv_find(&surv,id)].kind==EMPTY_BOTTLE);
 assert(char_actor_style(24.5f+285,24.5f+80)==char_actor_style(22.5f+287,26.5f+78));
 // Local spawn table must match world marker and never silently fall back for a selected unavailable town.
 FILE *f=fopen("spawns.txt","w");assert(f);fputs("PZSPAWN1 309 104 1 20\n0 123 456\n0 124 456\n2 1000 1001\n",f);fclose(f);assert(spawn1010_read("spawns.txt",&info)==3);
 assert(spawn1010_available(0)&&spawn1010_available(1)&&spawn1010_available(3)&&!spawn1010_available(2));assert(!spawn112_pick("missing-world/",0,99,&info,&px,&py));
 f=fopen("spawns.txt","w");assert(f);fputs("PZSPAWN1 309 104 1 21\n0 123 456\n",f);fclose(f);assert(!spawn1010_read("spawns.txt",&info)&&!spawn1010_available(1));remove("spawns.txt");
 puts("PASS: indoor exterior draw concealment and window LOS, timed drink/refill, cancellation, stable zombie appearance seed, inventory/backpack refill, full bottle guard, unreachable water, validated spawn table and town selection");return 0;
}
