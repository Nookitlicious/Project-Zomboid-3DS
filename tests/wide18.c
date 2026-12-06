#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static int drawn(const W10Tile *t){for(unsigned i=0;i<draw_n;i++)if(draw_list[i].t==t)return 1;return 0;}
int main(void){
 static const float expected[]={.50f,.60f,.70f,.85f,1.f,1.15f,1.3f,1.5f};
 mode=2;visibility_mode=3;zoom_step=1;for(int i=0;i<20;i++)zoom_adjust(-1);assert(camera_zoom()==.50f);
 for(int i=0;i<8;i++){assert(camera_zoom()==expected[i]);zoom_adjust(1);}assert(camera_zoom()==1.5f);assert(mode==2&&visibility_mode==3);
 zoom_step=1;assert(view_radius18(camera_zoom())==12);zoom_step=7;assert(view_radius18(camera_zoom())==14);
 pan_x=100;pan_y=65;assert(view_radius18(camera_zoom())==21);
 info.pages=1;info.chunks=2;W10Chunk *a=chunks,*b=chunks+1;a->state=b->state=2;a->x=30;a->y=10;b->x=32;b->y=10;
 memset(a->links,127,sizeof a->links);memset(b->links,127,sizeof b->links);
 b->n=1;b->tiles[0]=(W10Tile){.x=5,.y=6,.flags=VIEW_FLOOR,.w=64,.h=32,.dx=-32,.dy=-16};
 collect(305.5,104.5,.50f);assert(drawn(b->tiles));collect(305.5,104.5,1.f);assert(!drawn(b->tiles));
 pan_x=pan_y=0;g12_new(543);game_loaded=1;game_screen=2;g12_sync(305.5,104.5);zoom_step=7;
 assert(g12_checkpoint("wide.sav",305.5,104.5,0));zoom_step=1;double x,y;int d;assert(g12_load("wide.sav",&x,&y,&d));assert(camera_zoom()==.50f&&x==305.5&&y==104.5);remove("wide.sav");
 puts("PASS: eight ordered zoom steps, independent LOS/prefetch, expanded view bounds with pan, distant visible tile, wide zoom save reload");return 0;
}
