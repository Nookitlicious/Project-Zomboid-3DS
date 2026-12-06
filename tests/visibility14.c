#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 info.chunks=10;info.pages=1;W10Chunk *a=chunks,*b=chunks+1;
 a->state=b->state=2;a->x=30;a->y=10;b->x=31;b->y=10;
 memset(a->grid,0,sizeof a->grid);memset(b->grid,0,sizeof b->grid);memset(a->links,127,sizeof a->links);memset(b->links,127,sizeof b->links);
 // West wall on first square across the chunk boundary.
 b->grid[4*10]=BLOCK_W;g12_new(123);g12_sync(309.5,104.5);g12_visibility(309.5,104.5,0);
 float x=309.5-ox,y=104.5-oy;assert(!g12_ray(x,y,x+1,y,0));
 b->meta[40]=64;g12_sync(309.5,104.5);g12_visibility(309.5,104.5,0);assert(g12_ray(x,y,x+1,y,0));
 b->meta[40]=0;b->grid[40]=DOOR_W;g12_sync(309.5,104.5);g12_visibility(309.5,104.5,0);assert(!g12_ray(x,y,x+1,y,0));assert(g12_door(309.5,104.5)==1);g12_visibility(309.5,104.5,0);assert(g12_ray(x,y,x+1,y,0));
 // Missing chunk is opaque, including rays to another loaded chunk across it.
 b->state=0;g12_sync(309.5,104.5);g12_visibility(309.5,104.5,0);assert(!g12_ray(x,y,x+1,y,0));b->state=2;
 // Exact corners must not leak sight through either wall.
 a->grid[55]=BLOCK_W;g12_sync(304.5,104.5);g12_visibility(304.5,104.5,0);assert(!g12_ray(24.5,24.5,25.5,25.5,0));a->grid[55]=0;
 // Four independent LOS settings, zoom and loading mode never change.
 float zoom=camera_zoom();int m=mode;visibility_mode=0;g12_sync(304.5,104.5);g12_visibility(304.5,104.5,0);assert(!g12_ray(24.5,24.5,31.5,24.5,0));visibility_setting(1);g12_visibility(304.5,104.5,0);assert(g12_ray(24.5,24.5,31.5,24.5,0));assert(zoom==camera_zoom()&&m==mode);
 // Separated interior footprints cannot select the adjacent building.
 a->meta[44]=1;b->meta[44]=1;g12_sync(304.5,104.5);g12_visibility(304.5,104.5,0);assert(active_group>=0);assert(building_group[24*SIDE+34]!=active_group);assert(!world_can_fade(active_group,building_group[24*SIDE+34],0,1));
 assert(wall_player_alpha(VIEW_WALL,0,0,11,10,180,70,40,70,200,120,1,96)<1);assert(wall_alpha_step(.12f,1,.05f)<1);
 // original movement stances
 sneak=1;assert(stance_speed10(1,100)==1.15f);sneak=0;sprint=1;assert(stance_speed10(0,100)>6);aim=1;assert(stance_speed10(0,100)==1.35f);
 // firearm reload consumes ammunition and cannot exceed clip.
 inv_add(&surv,PISTOL);inv_add(&surv,AMMO);surv.gun=1;surv.rounds=0;assert(q_start(&queue,&surv,Q_RELOAD,0,0));reload10(3,0);assert(surv.rounds==1&&!surv.bag[AMMO]);
 puts("PASS: cross-chunk walls/windows/doors, absent chunks, conservative corners, independent LOS ranges, separate building footprints, wall fading, legacy movement stances and timed reload");return 0;
}
