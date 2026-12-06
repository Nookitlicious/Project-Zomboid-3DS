#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static int drawn(const W10Tile *t){for(unsigned i=0;i<draw_n;i++)if(draw_list[i].t==t)return 1;return 0;}
static float alpha(const W10Tile *t){for(unsigned i=0;i<draw_n;i++)if(draw_list[i].t==t)return draw_list[i].alpha;return -1;}
static void relation(W10Chunk *c,int cell,int o,int rel){c->room_edges[cell/2]|=rel<<((cell%2)*4+2*o);}
int main(void){
 info.chunks=1;info.pages=1;W10Chunk *a=chunks;a->state=2;a->x=30;a->y=10;memset(a->links,127,sizeof a->links);
 for(int y=3;y<=5;y++)for(int x=3;x<=5;x++)a->meta[y*10+x]=1;
 a->meta[46]=1;a->grid[46]=DOOR_W;relation(a,46,1,2);
 a->grid[44]=BLOCK_W;relation(a,44,1,1); /* Original same-room ID, furniture/edge false split. */
 a->n=5;
 a->tiles[0]=(W10Tile){.x=3,.y=3,.flags=VIEW_WALL,.w=64,.h=96,.dx=-32,.dy=-96};
 a->tiles[1]=(W10Tile){.x=6,.y=4,.flags=VIEW_WALL,.w=64,.h=96,.dx=-32,.dy=-96};
 a->tiles[2]=(W10Tile){.x=5,.y=5,.flags=0,.w=64,.h=50,.dx=-32,.dy=-40};
 a->tiles[3]=(W10Tile){.x=6,.y=4,.flags=0,.w=64,.h=50,.dx=-32,.dy=-40};
 a->tiles[4]=(W10Tile){.x=4,.y=4,.flags=VIEW_FLOOR,.w=64,.h=32,.dx=-32,.dy=-16};
 g12_new(123);game_loaded=1;game_screen=2;visibility_mode=0;
 g12_sync(303.5,104.5);g12_visibility(303.5,104.5,0);
 int pc=local_cell(303.5-ox,104.5-oy),own=local_cell(305.5-ox,105.5-oy),other=local_cell(306.5-ox,104.5-oy);
 assert(room_approx[pc]==room_approx[own]&&room_approx[pc]!=room_approx[other]);assert(visible[own]&&!visible[other]);
 for(int dir=0;dir<8;dir++){g12_visibility(303.5,104.5,dir);collect(303.5,104.5,1);assert(drawn(&a->tiles[0]));assert(!drawn(&a->tiles[1]));assert(drawn(&a->tiles[2])&&alpha(&a->tiles[2])==1.f);assert(!drawn(&a->tiles[3]));assert(drawn(&a->tiles[4]));}
 assert(!reach(sim_grid,305.99f-ox,104.5f-oy,306.01f-ox,104.5f-oy));
 /* A room boundary remains a room boundary even after the door is opened. */
 sim_grid[other]&=~DOOR_W;g12_visibility(306.5,104.5,0);assert(room_approx[pc]!=room_approx[other]);assert(room_x111r==306&&room_y111r==104);
 puts("PASS: room metadata, visible furniture draw list and opacity, foreground wall omitted, back wall retained, closed-room furniture hidden, physical reach unchanged");return 0;
}
