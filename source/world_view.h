#ifndef PZ_WORLD_VIEW_H
#define PZ_WORLD_VIEW_H
#include <math.h>
#include "movement.h"
#define VIEW_FLOOR 1
#define VIEW_WALL 2
#define VIEW_UPPER 4
#define VIEW_OPENING 8
#define FLOOR_RISE 96.f
/* Original world format does not store sprite names. Only short outdoor,
 * nonstructural, nonblocking, noncontainer details qualify as ground decor.
 * Keep tall vegetation, doors, furniture, walls and upper stories unchanged. */
static int world_low_decor30a(int flags,int door,int collision,int meta,int w,int h,int dy){
 return (flags&15)==0&&!(flags>>4)&&!door&&!(collision&(BLOCK_N|BLOCK_W|BLOCK_SOLID|DOOR_N|DOOR_W))&&!(meta&1)&&!((meta>>2)&7)&&w<=96&&h<=64&&dy>=-64;
}
/* Distinct strata prevent ground decals from covering actors even when the
 * local camera moves across tile boundaries. All structural and actor keys
 * retain the original diagonal ordering inside their stratum. */
#define W30_STRIDE 1048576
#define W30_DECOR 262144
#define W30_OBJECT 524288
static int world_tile_key30a(int level,int flags,int low,int dx,int dy){return level*W30_STRIDE+((flags&VIEW_FLOOR)?0:low?W30_DECOR:W30_OBJECT)+65536+(dx+dy+64)*64+dx+32;}
static int world_actor_key30a(int floor,int dx,int dy,int tie){return floor*W30_STRIDE+W30_OBJECT+65536+(dx+dy+64)*64+tie;}
static int world_key_object30a(int key){return key%W30_STRIDE>=W30_OBJECT;}
static int room_at(const int *rooms,float x,float y){int cell=local_cell(x,y);return rooms&&cell>=0?rooms[cell]:-1;}
/* Keep the indexed byte access in a separate function on ARM. The matching
 * crash instruction loads a byte at the offset of Survival.lamps. */
#if defined(__GNUC__) && !defined(__clang__) && __GNUC__ >= 9
__attribute__((noipa))
#elif defined(__GNUC__)
__attribute__((noinline))
#endif
static int room_lamp_on(const unsigned char *lamps,int floor,float x,float y){int cell=local_cell(x,y);return lamps&&floor==0&&cell>=0&&lamps[cell]!=0;}
static void world_screen(float wx,float wy,float cx,float cy,float zoom,int layer,float *x,float *y){*x=200+((wx-wy)*32-cx)*zoom;*y=120+((wx+wy)*16-cy-layer*FLOOR_RISE)*zoom;}
static int world_upper_cover(int tx,int ty,float px,float py,float sx,float sy,float w,float h,float footx,float footy,float zoom,float height){
 float dx=tx+.5f-px,dy=ty+.5f-py;
 return dx*dx+dy*dy<144&&sx<footx+10*zoom&&sx+w>footx-10*zoom&&sy<footy&&sy+h>footy-height;
}
/* Adjacent interior tiles form a conservative building footprint. Upper tiles
 * inherit the nearest footprint; unrelated structures retain their roofs. */
static void world_build_groups267(const int *rooms,short *groups,int *queue){for(int i=0;i<SIDE*SIDE;i++)groups[i]=-1;int group=0;
 for(int i=0;i<SIDE*SIDE;i++){if(rooms[i]<0||groups[i]>=0)continue;int head=0,tail=0;groups[i]=group;queue[tail++]=i;
  while(head<tail){int a=queue[head++],x=a%SIDE,y=a/SIDE;const int dx[]={1,-1,0,0},dy[]={0,0,1,-1};for(int j=0;j<4;j++){int nx=x+dx[j],ny=y+dy[j];if(nx<0||ny<0||nx>=SIDE||ny>=SIDE)continue;int n=ny*SIDE+nx;if(rooms[n]>=0&&groups[n]<0){groups[n]=group;queue[tail++]=n;}}}group++;
 }
}
static void world_build_groups(const int *rooms,short *groups){static int queue[SIDE*SIDE];world_build_groups267(rooms,groups,queue);}
static int world_group_near(const short *groups,int x,int y){if(x>=0&&x<SIDE&&y>=0&&y<SIDE&&groups[y*SIDE+x]>=0)return groups[y*SIDE+x];int best=-1,d=10;for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++){int a=x+dx,b=y+dy,q=dx*dx+dy*dy;if(a<0||b<0||a>=SIDE||b>=SIDE||q>=d)continue;int g=groups[b*SIDE+a];if(g>=0){best=g;d=q;}}return best;}
static int world_hide_upper(int manual,int active,int tilegroup){return manual||(active>=0&&active==tilegroup);}
/* Conservative cutaway: indoor roofs near the player disappear; only foreground
 * walls that actually cross the survivor's screen-space silhouette fade. */
static float world_opacity(int flags,int layer,int tx,int ty,float px,float py,int indoor,float sx,float sy,float w,float h,float footx,float footy,float zoom,float height){
 float dx=tx+.5f-px,dy=ty+.5f-py,d=dx*dx+dy*dy;
 int cover=sx<footx+10*zoom&&sx+w>footx-10*zoom&&sy<footy&&sy+h>footy-height;
 if(layer){if(indoor&&d<144)return 0; if(cover&&d<144)return 0.f;return 1;}
 if((flags&VIEW_WALL)&&d<64&&tx+ty>=(int)px+(int)py-1){if(cover)return .12f;if(indoor&&sx<footx+75*zoom&&sx+w>footx-75*zoom&&sy<footy+30*zoom&&sy+h>footy-105*zoom)return .20f;}
 if(!(flags&VIEW_FLOOR)&&cover&&d<9&&tx+ty>=(int)px+(int)py)return .22f;
 return 1;
}
/* Facing cone in isometric screen space; close-range peripheral awareness. */
static int view_cone(float x,float y,float tx,float ty,int dir){float dx=tx-x,dy=ty-y,r=dx*dx+dy*dy;if(r<=9.f)return 1;if(r>14.f*14.f)return 0;static const float sn[]={0,.70710678f,1,.70710678f,0,-.70710678f,-1,-.70710678f},cs[]={1,.70710678f,0,-.70710678f,-1,-.70710678f,0,.70710678f};float sx=dx-dy,sy=dx+dy,dot=sx*sn[dir&7]-sy*cs[dir&7];return dot>0&&dot*dot>.0144f*(sx*sx+sy*sy);}
static int world_cutaway_wall(int flags,int active,int group,int tx,int ty,float px,float py){return (flags&VIEW_WALL)&&!(flags&VIEW_OPENING)&&active>=0&&group==active&&tx+ty>=(int)px+(int)py-1&&((tx+.5f-px)*(tx+.5f-px)+(ty+.5f-py)*(ty+.5f-py)<64.f);}
/* Interior concealment is independent of roof cutaways. Never reveal unseen
 * furniture, even in a remembered room or with the manual roof toggle. */
static int world_conceal(int flags,int room,int visible,int level,int player_level){
 if(room<0)return 0;
 if(level==player_level&&visible)return 0;
 if(flags&(VIEW_WALL|VIEW_OPENING|VIEW_FLOOR))return 0;
 return 1;
}
static float world_light(int visible,int seen,int indoor){return visible?0.f:indoor?(seen?.88f:1.f):seen?.32f:.65f;}
static int world_scene_visible(int los,int cone,int same_room,int outdoor,float distance2){return los&&(cone||same_room||(outdoor&&distance2<=64.f));}
static float world_scene_shade(int visible,int seen,int indoor){return visible?0.f:indoor?(seen?.88f:1.f):seen?.18f:.32f;}
/* Indoor cutaway is a camera effect, not permission to reveal unseen outdoors. */
static float world_scene_shade1010(int visible,int seen,int tile_indoor,int viewer_indoor){return viewer_indoor&&!visible&&!tile_indoor?1.f:world_scene_shade(visible,seen,tile_indoor);}
/* Remembered exterior ground gives spatial context indoors without revealing
 * unseen furniture, actors, or unexplored ground. */
static float world_scene_shade1015a(int visible,int seen,int tile_indoor,int viewer_indoor,int flags,int same_floor){
 if(viewer_indoor&&!tile_indoor&&!visible&&seen&&same_floor&&(flags&VIEW_FLOOR))return .62f;
 return world_scene_shade1010(visible,seen,tile_indoor,viewer_indoor);
}
static int world_exterior_conceal1010(int flags,int viewer_indoor,int tile_indoor,int visible){return viewer_indoor&&!tile_indoor&&!visible&&!(flags&(VIEW_WALL|VIEW_OPENING|VIEW_FLOOR));}
static int world_can_fade(int active,int group,int room,int visible){return active>=0&&group==active&&(room<0||visible);}
/* Exact tile membership for indoor roof selection; never select an adjacent house. */
static int world_active_group(const short *groups,int x,int y){return x>=0&&y>=0&&x<SIDE&&y<SIDE?groups[y*SIDE+x]:-1;}

/* On an upper story, omit concealed lower-story interior details under
 * the active building footprint. Keep floors and perimeter walls as context.
 * Never apply during a stair transition or to another building. */
static int world_lower_hide11f(int flags,int level,int floor,int active,int group,int covered,int interior,int surrounded,int on_stairs){
 if(on_stairs||floor<=0||level>=floor||active<0||group!=active||!covered||!interior||(flags&VIEW_FLOOR))return 0;
 return !(flags&(VIEW_WALL|VIEW_OPENING))||surrounded;
}
/* Unseen interior walls should not be brightened just for being walls.
 * A wall bordering a visible tile may retain the normal boundary shading. */
static float world_wall_shade11f(float shade,int floor,int player_floor,int los,int boundary){
 if(floor==player_floor&&(los||boundary))return fminf(shade,.8f);
 return shade;
}
/* A foreground wall is a camera obstruction, not a visibility permission.
 * Test actual projected sprite bounds, independent of room/building groups. */
static float wall_player_alpha(int flags,int layer,int player_layer,int tile_depth,int player_depth,float sx,float sy,float w,float h,float footx,float footy,float zoom,float height){
 if(!(flags&VIEW_WALL)||layer<player_layer||(layer==player_layer&&tile_depth<player_depth))return 1.f;
 float margin=12.f*zoom;
 if(sx<footx+margin&&sx+w>footx-margin&&sy<footy+3*zoom&&sy+h>footy-height)return (flags&VIEW_OPENING)?.34f:.12f;
 return 1.f;
}
/* Static indoor scenery is not a facing-dependent enemy detection test.
 * Adjacent rooms still require real LOS through an opening. */
static int world_static_candidate11g(int viewer_indoor,int target_indoor,int cone,int same_room,int outdoor,float d2){
 return (viewer_indoor&&target_indoor)||cone||same_room||(outdoor&&d2<=64.f);
}
static int world_static_visible11g(int los,int viewer_indoor,int target_indoor,int cone,int same_room,int outdoor,float d2){
 return los&&world_static_candidate11g(viewer_indoor,target_indoor,cone,same_room,outdoor,d2);
}
static int world_actor_visible11g(int dead,int same_floor,int scene,int actor){
 return same_floor&&(dead?scene:actor);
}
/* Fade in both directions, with a faster cutaway to keep the player readable. */
static float wall_alpha_step(float previous,float target,float dt){
 dt=fmaxf(0.f,fminf(.05f,dt));
 if(target<previous)return fmaxf(target,previous-dt*10.f);
 return fminf(target,previous+dt*3.f);
}
/* Only nearby, visible foreground walls of the current building cut away.
 * Keep back walls and the walls of closed rooms opaque. */
static float world_room_cutaway11g(int flags,int active,int group,int boundary,int tile_depth,int player_depth,float sx,float sy,float w,float h,float footx,float footy,float zoom){
 if(active<0||active!=group||!boundary||!(flags&VIEW_WALL)||tile_depth<player_depth)return 1.f;
 float margin=44.f*zoom;
 if(sx>=footx+margin||sx+w<=footx-margin||sy>=footy+16.f*zoom||sy+h<=footy-88.f*zoom)return 1.f;
 return (flags&VIEW_OPENING)?.48f:.32f;
}
/* Hide actual overlapping upper geometry even when the exporter did not
 * assign a building footprint (roof overhangs often have no room ID). */
static int roof_occludes26(int indoor,int level,int player_level,int same_group,int tx,int ty,float px,float py,float sx,float sy,float w,float h,float footx,float footy,float zoom,float height){
 if(level<=player_level)return 0;float dx=tx+.5f-px,dy=ty+.5f-py,d=dx*dx+dy*dy;
 if(indoor&&same_group)return 1;
 if(d>=196)return 0;
 float margin=indoor?45*zoom:13*zoom;
 return sx<footx+margin&&sx+w>footx-margin&&sy<footy+8*zoom&&sy+h>footy-height-(indoor?24*zoom:0);
}
#endif
