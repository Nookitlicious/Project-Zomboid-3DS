#ifndef PZ_TRAVEL_H
#define PZ_TRAVEL_H
/* Ground-floor BFS, separate from zombie navigation. Rebuild only on target
 * selection or when a route is blocked. Manual input cancels it. */
static int map_pixel_size(int region){return region>0?144/region:3;}
static int map_origin_x(int region){return (320-map_pixel_size(region)*region)/2;}
static int map_pick(int region,int x,int y,int *tx,int *ty){int sz=map_pixel_size(region),ox=map_origin_x(region);if(sz<=0||x<ox||y<42||x>=ox+region*sz||y>=42+region*sz)return 0;*tx=(x-ox)/sz;*ty=(y-42)/sz;return 1;}
typedef struct {int active,tx,ty;short dist[CELLS];} Travel;
static int travel_start(Travel *t,const unsigned char *g,int tx,int ty,float x,float y){t->active=0;if(!g||local_cell(x,y)<0||tx<0||tx>=SIDE||ty<0||ty>=SIDE||getflag(g,tx,ty)&BLOCK_SOLID)return 0;nav_build(t->dist,g,tx,ty);if(t->dist[(int)y*SIDE+(int)x]<0)return 0;t->tx=tx;t->ty=ty;t->active=1;return 1;}
static int travel_vector(Travel *t,const unsigned char *g,float x,float y,float *dx,float *dy){*dx=*dy=0;if(!t->active)return 0;if(!g||local_cell(x,y)<0){t->active=0;return 0;}int a=(int)x,b=(int)y,d=t->dist[b*SIDE+a];float tx=a+.5f,ty=b+.5f;if(d<0){t->active=0;return 0;}if(d==0&&gap2(x,y,tx,ty)<.025f){t->active=0;return 0;}if(d>0){int best=d;for(int k=0;k<4;k++){int nx=a+sx4[k],ny=b+sy4[k];if(!edge_ok(g,a,b,nx,ny))continue;int nd=t->dist[ny*SIDE+nx];if(nd>=0&&nd<best){best=nd;tx=nx+.5f;ty=ny+.5f;}}if(best==d){t->active=0;return 0;}}
 float vx=tx-x,vy=ty-y,r=sqrtf(vx*vx+vy*vy);if(r<.001f)return 0;*dx=(vx-vy)*.70710678f/r;*dy=(vx+vy)*.70710678f/r;return 1;}
static float stance_speed(int sneak,int sprint,int jog,int aim,int rest,float stamina){if(rest)return 0;if(aim)return 1.35f;if(sneak)return 1.15f;if(stamina>12&&sprint)return 6.1f;if(stamina>5&&jog)return 4.5f;return 2.5f;}
static int time_factor(int mode){static const int rates[]={0,1,2,4,8};return mode>=0&&mode<5?rates[mode]:1;}
static int danger_near(const Survival *s,float x,float y){for(int i=0;i<s->nz;i++)if(s->z[i].floor==s->floor&&s->z[i].hp>0&&gap2(x,y,s->z[i].x,s->z[i].y)<16)return 1;return 0;}
#endif
