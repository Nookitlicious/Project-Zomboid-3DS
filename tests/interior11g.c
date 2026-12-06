#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static int drawn(const W10Tile *t){for(unsigned i=0;i<draw_n;i++)if(draw_list[i].t==t)return 1;return 0;}
int main(void){
 info.chunks=2;info.pages=1;W10Chunk *a=chunks,*b=chunks+1;
 a->state=b->state=2;a->x=30;a->y=10;b->x=31;b->y=10;
 memset(a->links,127,sizeof a->links);memset(b->links,127,sizeof b->links);
 /* One indoor corridor, divided by a closed west door. */
 for(int x=0;x<10;x++){a->meta[40+x]=1;b->meta[40+x]=1;}
 b->grid[40]=BLOCK_W|DOOR_W;
 b->n=1;b->tiles[0]=(W10Tile){.x=0,.y=4,.flags=0,.w=64,.h=64,.dx=-32,.dy=-40};
 g12_new(123);game_loaded=1;game_screen=2;visibility_mode=2;
 g12_sync(306.5,104.5);g12_visibility(306.5,104.5,0);
 int cell=local_cell(310.5-ox,104.5-oy);assert(cell>=0&&indoor);
 assert(!visible[cell]&&!actor_visible[cell]);collect(306.5,104.5,1);assert(!drawn(&b->tiles[0]));
 /* Same structural partition but open door: furniture and dead bodies are
  * visible in both directions, live enemies still obey the facing cone. */
 sim_grid[cell]&=~(BLOCK_W|DOOR_W);g12_visibility(306.5,104.5,0);
 assert(visible[cell]&&!actor_visible[cell]);assert(world_actor_visible11g(1,1,visible[cell],actor_visible[cell]));assert(!world_actor_visible11g(0,1,visible[cell],actor_visible[cell]));
 collect(306.5,104.5,1);assert(drawn(&b->tiles[0]));
 g12_visibility(306.5,104.5,4);assert(visible[cell]&&actor_visible[cell]);
 g12_visibility(306.5,104.5,0);assert(visible[cell]&&!actor_visible[cell]);
 sim_grid[cell]|=BLOCK_W|DOOR_W;g12_visibility(306.5,104.5,0);assert(!visible[cell]&&!world_actor_visible11g(1,1,visible[cell],actor_visible[cell]));
 assert(!world_actor_visible11g(1,0,1,1));assert(!world_actor_visible11g(0,0,1,1));
 /* Real cache transitions, not just helper math. */
 W10Tile w={.flags=VIEW_WALL,.w=64,.h=100};memset(fade14,0,sizeof fade14);fade_frame=1;visual_dt=.033f;
 assert(smooth_wall14(310,104,&w,1.f)==1.f);fade_frame++;
 float t=smooth_wall14(310,104,&w,.12f);assert(t<1.f&&t>.12f);assert(smooth_wall14(310,104,&w,.12f)==t);fade_frame++;
 float t2=smooth_wall14(310,104,&w,.12f);assert(t2<t&&t2>=.12f);fade_frame++;float t3=smooth_wall14(310,104,&w,1.f);assert(t3>t2&&t3<1.f);
 assert(world_room_cutaway11g(VIEW_WALL,1,1,1,10,10,180,60,40,90,200,120,1)<1);
 assert(world_room_cutaway11g(VIEW_WALL,1,1,0,10,10,180,60,40,90,200,120,1)==1);
 assert(world_room_cutaway11g(VIEW_WALL,1,1,1,9,10,180,60,40,90,200,120,1)==1);
 assert(world_room_cutaway11g(VIEW_WALL,1,2,1,10,10,180,60,40,90,200,120,1)==1);
 puts("PASS: stable indoor scenery across facing changes; corpses use scene LOS, live actors use facing; closed door concealment, other floors, gradual wall cutaway/recovery");return 0;
}
