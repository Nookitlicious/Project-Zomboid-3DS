#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static int drawn(const W10Tile *t){for(unsigned i=0;i<draw_n;i++)if(draw_list[i].t==t)return (int)i;return -1;}
int main(void){
 info.chunks=2;info.pages=1;W10Chunk *a=chunks,*b=chunks+1;
 a->state=b->state=2;a->x=30;a->y=10;b->x=31;b->y=10;
 memset(a->links,127,sizeof a->links);memset(b->links,127,sizeof b->links);
 // Footprint crosses a chunk boundary; second house is separated by a gap.
 a->meta[49]=0;a->meta[39]=1;b->meta[30]=1;b->meta[40]=1;b->meta[41]=1;b->meta[45]=1;b->grid[45]=BLOCK_W;
 b->n=4;
 b->tiles[0]=(W10Tile){.x=0,.y=4,.flags=VIEW_WALL,.w=64,.h=100,.dx=-48,.dy=-95};
 b->tiles[1]=(W10Tile){.x=0,.y=4,.flags=16|VIEW_WALL,.w=64,.h=100,.dx=-48,.dy=0};
 b->tiles[2]=(W10Tile){.x=1,.y=4,.flags=16|VIEW_FLOOR,.w=64,.h=32,.dx=-32,.dy=0};
 b->tiles[3]=(W10Tile){.x=5,.y=4,.flags=16|VIEW_WALL,.w=64,.h=100,.dx=-32,.dy=0};
 g12_new(87);game_loaded=1;game_screen=2;g12_sync(309.5,104.5);g12_visibility(309.5,104.5,4);
 assert(!indoor);int g=group17(310,104);assert(g>=0&&g==group17(309,103)&&g==group17(311,104)&&g!=group17(315,104));
 assert(obstruct17(309.5,104.5,1,0)==g);
 collect(309.5,104.5,1);assert(drawn(&b->tiles[1])<0&&drawn(&b->tiles[2])<0);assert(drawn(&b->tiles[3])>=0);int i=drawn(&b->tiles[0]);assert(i>=0&&draw_list[i].alpha<=.28f);
 // Upper floors use the original ground building footprint even upstairs.
 surv.floor=1;b->meta[140]=1;g12_sync(310.5,104.5);g12_visibility(310.5,104.5,4);assert(indoor&&active_group==group17(310,104));assert(hide_upper17(2,1,active_group,-1,0,0));assert(!hide_upper17(2,1,group17(315,104),-1,0,0));
 puts("PASS: original whole-building obstruction, cross-chunk footprint, foreground wall fade, unrelated building retained, upper-floor footprint");return 0;
}
