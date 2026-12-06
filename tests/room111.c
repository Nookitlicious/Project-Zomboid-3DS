#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 info.chunks=2;info.pages=1;W10Chunk *a=chunks,*b=chunks+1;a->state=b->state=2;a->x=30;a->y=10;b->x=31;b->y=10;
 memset(a->links,127,sizeof a->links);memset(b->links,127,sizeof b->links);
 for(int x=2;x<10;x++)a->meta[40+x]=1;
 for(int y=4;y<=7;y++)a->meta[y*10+8]=1;
 for(int x=0;x<10;x++)b->meta[40+x]=1;
 a->grid[58]=BLOCK_N;a->meta[59]=a->meta[69]=1;b->grid[40]=DOOR_W;
 g12_new(123);game_loaded=1;game_screen=2;visibility_mode=0;
 g12_sync(303.5,104.5);g12_visibility(303.5,104.5,0);
 int own=local_cell(308.5-ox,107.5-oy),next=local_cell(310.5-ox,104.5-oy),pc=local_cell(303.5-ox,104.5-oy);
 assert(own>=0&&next>=0&&room_approx[own]==room_approx[pc]&&room_approx[next]!=room_approx[pc]);
 assert(visible[own]&&actor_visible[own]);assert(!visible[next]&&!actor_visible[next]);
 for(int dir=0;dir<8;dir++){g12_visibility(303.5,104.5,dir);assert(visible[own]&&actor_visible[own]);assert(!visible[next]);}
 sim_grid[next]&=~DOOR_W;g12_visibility(310.5,104.5,0);
 int far=local_cell(319.5-ox,104.5-oy);assert(far>=0&&room_approx[far]==room_approx[next]&&visible[far]&&actor_visible[far]);
 assert(reach(sim_grid,309.99f-ox,104.5f-oy,310.01f-ox,104.5f-oy));
 sim_grid[next]|=DOOR_W;assert(!reach(sim_grid,309.99f-ox,104.5f-oy,310.01f-ox,104.5f-oy));
 g12_visibility(310.5,104.5,0);assert(!visible[pc]);
 /* A player-built wall also partitions the original metadata room. */
 int divider=local_cell(306.5-ox,104.5-oy);sim_grid[divider]|=BLOCK_W;
 g12_visibility(303.5,104.5,0);assert(room_approx[own]!=room_approx[pc]);sim_grid[divider]&=~BLOCK_W;
 /* Same coordinates on a different story remain separate. */
 int z1=100+44;a->meta[z1]=1;sim_valid=0;g12_sync(304.5,104.5);surv.floor=1;g12_visibility(304.5,104.5,0);int upstairs=local_cell(304.5-ox,104.5-oy);assert(visible[upstairs]&&room_approx[own]!=room_approx[upstairs]);assert(!world_actor_visible11g(0,0,1,1));
 puts("PASS: whole loaded L-shaped room visible across all facings and beyond LOS radius; adjacent closed room stays hidden; physical door reach unchanged");return 0;
}
