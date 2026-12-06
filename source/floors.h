#ifndef PZ_FLOORS_H
#define PZ_FLOORS_H
#include <stdio.h>
#ifndef PZ_WORLD_OPEN
#define PZ_WORLD_OPEN fopen
#endif
#include "movement.h"
#define FLOOR_LINKS 256
static unsigned char floor_grid[3][SIDE*SIDE], floor_live[3][SIDE*SIDE];static int floor_live_ready;static int floor_rooms[3][SIDE*SIDE];
typedef struct {int floor,x,y,tx,ty;} StairLink;
static StairLink stairs[FLOOR_LINKS];static int stair_n, floors_ready;
static const unsigned char *level_grid(const unsigned char *g,int floor){return floor==0?g:floor>=1&&floor<=3&&floors_ready?(floor_live_ready?floor_live[floor-1]:floor_grid[floor-1]):NULL;}
static void floors_reset(void){memcpy(floor_live,floor_grid,sizeof floor_live);floor_live_ready=floors_ready;}
static int stairs_load(const char *root,const unsigned char *g){char p[160],magic[16];int n;floors_ready=stair_n=floor_live_ready=0;snprintf(p,sizeof p,"%sfloors.txt",root);FILE *f=PZ_WORLD_OPEN(p,"r");if(!f)return 0;int ok=fscanf(f,"%15s %d",magic,&n)==2&&!strcmp(magic,"PZFLOOR1")&&n>=0&&n<=FLOOR_LINKS;
 for(int i=0;ok&&i<n;i++){StairLink *s=&stairs[i];ok=fscanf(f,"%d %d %d %d %d",&s->floor,&s->x,&s->y,&s->tx,&s->ty)==5&&s->floor>=0&&s->floor<3&&s->x>=0&&s->x<SIDE&&s->y>=0&&s->y<SIDE&&s->tx>=0&&s->tx<SIDE&&s->ty>=0&&s->ty<SIDE;}
 for(int j=0;ok&&j<3;j++)for(int i=0;ok&&i<SIDE*SIDE;i++){int v;ok=fscanf(f,"%d",&v)==1&&v>=0&&v<=31;if(ok)floor_grid[j][i]=v;}
 for(int j=0;ok&&j<3;j++)for(int i=0;ok&&i<SIDE*SIDE;i++)ok=fscanf(f,"%d",&floor_rooms[j][i])==1;
 fclose(f);if(!ok)return 0;floors_ready=1;
 for(int i=0;i<n;i++){StairLink *s=&stairs[i];const unsigned char *lo=level_grid(g,s->floor),*hi=level_grid(g,s->floor+1);if(getflag(lo,s->x,s->y)&BLOCK_SOLID||getflag(hi,s->tx,s->ty)&BLOCK_SOLID){floors_ready=0;return 0;}}
 stair_n=n;floors_reset();return n;
}
static int stairs_near(const unsigned char *g,int floor,float x,float y,int *target_floor,float *tx,float *ty){for(int i=0;i<stair_n;i++){StairLink *s=&stairs[i];int a,b,c,d,z;if(floor==s->floor){a=s->x;b=s->y;c=s->tx;d=s->ty;z=floor+1;}else if(floor==s->floor+1){a=s->tx;b=s->ty;c=s->x;d=s->y;z=floor-1;}else continue;const unsigned char *cur=level_grid(g,floor),*dest=level_grid(g,z);if(!cur||!dest||getflag(dest,c,d)&BLOCK_SOLID)continue;if((int)x!=a||(int)y!=b)continue;*target_floor=z;*tx=c+.5f;*ty=d+.5f;return 1;}return 0;}
/* Walk into the stair-facing edge, not merely across its approach tile.
 * A landing requires opposite travel to descend, preventing automatic bounce. */
static int stairs_walk(const unsigned char *g,int floor,float x,float y,float dx,float dy,int *nf,float *nx,float *ny){
 for(int i=0;i<stair_n;i++){const StairLink *l=&stairs[i];int a,b,c,d,z;
 if(floor==l->floor){a=l->x;b=l->y;c=l->tx;d=l->ty;z=floor+1;}else if(floor==l->floor+1){a=l->tx;b=l->ty;c=l->x;d=l->y;z=floor-1;}else continue;
 if((int)floorf(x)!=a||(int)floorf(y)!=b)continue;
 int ux=(c>a)-(c<a),uy=(d>b)-(d<b);if((!ux&&!uy)||(ux&&uy))continue;
 float along=dx*ux+dy*uy,across=dx*uy-dy*ux;
 if(along<=.0001f||along<fabsf(across))continue;
 float progress=(x-a-.5f)*ux+(y-b-.5f)*uy;
 float lateral=(x-a-.5f)*uy-(y-b-.5f)*ux;
 if(fabsf(lateral)>.40f||progress+along<.28f)continue;
 const unsigned char *dest=level_grid(g,z);if(!dest||getflag(dest,c,d)&BLOCK_SOLID)continue;
 *nf=z;*nx=c+.5f;*ny=d+.5f;return 1;
 }return 0;
}
static int upper_door(int floor,float x,float y,int apply){if(!floors_ready||floor<1||floor>3)return 0;if(!floor_live_ready)floors_reset();static unsigned char probe[SIDE*SIDE];memcpy(probe,floor_live[floor-1],sizeof probe);int d=toggle_door(probe,floor_grid[floor-1],x,y);if(d&&apply)memcpy(floor_live[floor-1],probe,sizeof probe);return d;}
#endif
