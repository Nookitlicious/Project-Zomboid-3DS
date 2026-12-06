#ifndef PZ_INTERACTIONS_H
#define PZ_INTERACTIONS_H
#include <stdio.h>
#ifndef PZ_WORLD_OPEN
#define PZ_WORLD_OPEN fopen
#endif
#include "actions.h"
/* N/W edge metadata comes only from the original map exporter. Walking and
 * zombie pathfinding keep treating these edges as barriers; climbing crosses one. */
enum { EDGE_NONE, EDGE_WINDOW, EDGE_FENCE, EDGE_TALL_FENCE };
enum { WIN_CLOSED, WIN_OPEN, WIN_BROKEN, WIN_CLEAR };
enum { WORLD_OPEN, WORLD_CLOSE, WORLD_SMASH, WORLD_CLEAR, WORLD_CLIMB };
static unsigned char world_edges[CELLS*2],world_glass[4][CELLS*2];
static void world_glass_note_floor(int floor,int id){if(floor>=0&&floor<4&&id>=0&&id<CELLS*2)world_glass[floor][id]=1;}
static void world_glass_note(int id){world_glass_note_floor(0,id);}static const Survival *world_state;
static int world_edge_cells(int id,int *x,int *y,int *nx,int *ny){
 if(id<0||id>=CELLS*2)return 0;
 int i=id/2;*x=i%SIDE;*y=i/SIDE;*nx=*x-(id%2);*ny=*y-!(id%2);return *nx>=0&&*ny>=0;
}
static int world_interact_dir(int id,float x,float y,int fallback){int a,b,c,d;if(!world_edge_cells(id,&a,&b,&c,&d))return fallback;float tx=((int)x==a&&(int)y==b?c:a)+.5f,ty=((int)x==a&&(int)y==b?d:b)+.5f;return char_direction((tx-x)-(ty-y),(tx-x)+(ty-y));}
static int stairs_start(TimedAction *q,Survival *s,const unsigned char *g,float x,float y){int nf;float nx,ny;if(!stairs_near(g,s->floor,x,y,&nf,&nx,&ny)||!q_start(q,s,Q_STAIRS,nf,0))return 0;q->fx=(int)nx;q->fy=(int)ny;q->left=q->total=fmaxf(1.1f,sqrtf(gap2(x,y,nx,ny))/.95f);s->msg=nf>s->floor?"Going upstairs":"Going downstairs";return 1;}
static float stairs_fraction(const TimedAction *q){return q->type==Q_STAIRS&&q->total>0?fmaxf(0.f,fminf(1.f,1.f-q->left/q->total)):0.f;}
static void stairs_visual(const TimedAction *q,int floor,float x,float y,float *vx,float *vy,float *vz){float t=stairs_fraction(q);*vx=x;*vy=y;*vz=floor;if(q->type==Q_STAIRS){*vx=x+(q->fx+.5f-x)*t;*vy=y+(q->fy+.5f-y)*t;*vz=floor+(q->target-floor)*t;}}
static int stairs_tick(TimedAction *q,Survival *s,const unsigned char *g,float *x,float *y,float dt,int moving){if(q->type!=Q_STAIRS)return 0;int nf;float nx,ny;if(s->dead||moving||s->hp<q->hp-.5f||!stairs_near(g,s->floor,*x,*y,&nf,&nx,&ny)||nf!=q->target||(int)nx!=q->fx||(int)ny!=q->fy){q_cancel(q,s);return 0;}q->hp=s->hp;q->left-=dt;if(q->left>0)return 0;s->msg=nf>s->floor?"Went upstairs":"Went downstairs";s->floor=nf;*x=nx;*y=ny;s->nav_timer=0;memset(q,0,sizeof *q);return 1;}
static int world_edge_valid(int id,const unsigned char *g){int x,y,nx,ny;if(!world_edge_cells(id,&x,&y,&nx,&ny))return 0;int a=getflag(g,x,y),b=getflag(g,nx,ny),wall=id%2?BLOCK_W:BLOCK_N,door=id%2?DOOR_W:DOOR_N;return !(a&BLOCK_SOLID)&&!(b&BLOCK_SOLID)&&(a&wall)&&!(a&door);}
static int world_edges_parse267(FILE *f,const unsigned char *g,unsigned char *out){char magic[20];int n;memset(out,0,CELLS*2);if(!f)return 0;int ok=fscanf(f,"%19s %d",magic,&n)==2&&!strcmp(magic,"PZEDGE1")&&n>=0&&n<=CELLS*2;for(int i=0;ok&&i<n;i++){int id,k;ok=fscanf(f,"%d %d",&id,&k)==2&&(k==EDGE_WINDOW||k==EDGE_FENCE)&&world_edge_valid(id,g)&&!out[id];if(ok)out[id]=k;}fclose(f);if(!ok){memset(out,0,CELLS*2);return 0;}return n;}
static int world_edges_load(const char *root,const unsigned char *g){char path[160];memset(world_glass,0,sizeof world_glass);snprintf(path,sizeof path,"%sinteractions.txt",root);return world_edges_parse267(PZ_WORLD_OPEN(path,"r"),g,world_edges);}

static int world_nearest(const unsigned char *g,float x,float y){if(!g||local_cell(x,y)<0)return -1;int a=(int)floorf(x),b=(int)floorf(y),best=-1;float dist=1.05f*1.05f;for(int k=0;k<4;k++){int tx=a+(k==3),ty=b+(k==1),o=k>=2;if(tx<0||ty<0||tx>=SIDE||ty>=SIDE)continue;int id=(ty*SIDE+tx)*2+o;if(!world_edges[id]||!world_edge_valid(id,g))continue;float ex=tx+(o?0:.5f),ey=ty+(o?.5f:0),d=gap2(x,y,ex,ey);if(d<dist){dist=d;best=id;}}return best;}
static int sight_edge_floor(const unsigned char *g,int x,int y,int nx,int ny,int floor){if(!g||x<0||y<0||nx<0||ny<0||x>=SIDE||y>=SIDE||nx>=SIDE||ny>=SIDE||abs(nx-x)+abs(ny-y)!=1)return 0;int tx=nx>x?nx:x,ty=ny>y?ny:y;int o=nx!=x;int cell=o?y*SIDE+tx:ty*SIDE+x;int bits=o?(BLOCK_W|DOOR_W):(BLOCK_N|DOOR_N);if(floor==0&&world_state&&(world_state->curtains[cell*2+o]||world_state->boards[cell*2+o]))return 0;if(floor==0&&world_state)for(int i=0;i<world_state->build_n;i++){Built b=world_state->built[i];if(b.cell==cell&&b.orient==o&&b.kind==BUILT_FENCE)return 1;}if(!(g[cell]&bits))return 1;return !(g[cell]&(o?DOOR_W:DOOR_N))&&floor>=0&&floor<4&&((floor==0&&world_edges[cell*2+o]==EDGE_WINDOW)||world_glass[floor][cell*2+o]);}
/* Grid DDA: at an exact corner both routes must be open, preventing diagonal
 * vision through two closed walls. Solid furniture does not block the sight ray;
 * structural N/W edges control visibility, including original glass openings. */
static int world_visible_floor(const unsigned char *g,float x,float y,float tx,float ty,int floor){
 if(!g||local_cell(x,y)<0||local_cell(tx,ty)<0||floor<0||floor>3||gap2(x,y,tx,ty)>196.f)return 0;
 int a=(int)floorf(x),b=(int)floorf(y),c=(int)floorf(tx),d=(int)floorf(ty);
 if(a<0||b<0||c<0||d<0||a>=SIDE||b>=SIDE||c>=SIDE||d>=SIDE)return 0;
 float dx=tx-x,dy=ty-y;int sx=dx>0?1:-1,sy=dy>0?1:-1;
 float ax=fabsf(dx),ay=fabsf(dy),ix=ax>0?1.f/ax:INFINITY,iy=ay>0?1.f/ay:INFINITY;
 float nx=ax>0?(sx>0?a+1-x:x-a)*ix:INFINITY,ny=ay>0?(sy>0?b+1-y:y-b)*iy:INFINITY;
 for(int i=0;i<2*SIDE&&(a!=c||b!=d);i++){
  if(a==c)nx=INFINITY;if(b==d)ny=INFINITY;
  if(fabsf(nx-ny)<1e-6f){if(!sight_edge_floor(g,a,b,a+sx,b,floor)||!sight_edge_floor(g,a,b,a,b+sy,floor)||!sight_edge_floor(g,a+sx,b,a+sx,b+sy,floor)||!sight_edge_floor(g,a,b+sy,a+sx,b+sy,floor))return 0;a+=sx;b+=sy;nx+=ix;ny+=iy;}
  else if(nx<ny){if(!sight_edge_floor(g,a,b,a+sx,b,floor))return 0;a+=sx;nx+=ix;}
  else {if(!sight_edge_floor(g,a,b,a,b+sy,floor))return 0;b+=sy;ny+=iy;}
 }
 return a==c&&b==d;
}
static int world_scene_ray(const unsigned char *g,float x,float y,int tx,int ty,int floor){
 if(world_visible_floor(g,x,y,tx+.5f,ty+.5f,floor))return 1;
 static const float inset[]={.23f,.77f};
 for(int a=0;a<2;a++)for(int b=0;b<2;b++)if(world_visible_floor(g,x,y,tx+inset[a],ty+inset[b],floor))return 1;return 0;
}
static int world_visible(const unsigned char *g,float x,float y,float tx,float ty){return world_visible_floor(g,x,y,tx,ty,0);}
static int world_is_fence(int id){return id>=0&&id<CELLS*2&&(world_edges[id]==EDGE_FENCE||world_edges[id]==EDGE_TALL_FENCE);}
static int world_operation(const Survival *s,int id,int alternate){if(id<0||id>=CELLS*2)return -1;if(world_is_fence(id))return alternate?-1:WORLD_CLIMB;if(world_edges[id]!=EDGE_WINDOW)return -1;if(s->boards[id])return -1;int state=s->windows[id];if(alternate)return state==WIN_CLOSED?WORLD_SMASH:state==WIN_OPEN?WORLD_CLOSE:state==WIN_BROKEN?WORLD_CLEAR:-1;return state==WIN_CLOSED?WORLD_OPEN:WORLD_CLIMB;}
static const char *world_prompt(const Survival *s,int id){if(id<0)return NULL;if(world_edges[id]==EDGE_TALL_FENCE)return "A: Climb tall fence";if(world_is_fence(id))return "A: Climb fence";if(s->boards[id])return "Barricaded window - Y: Menu";switch(s->windows[id]){case WIN_CLOSED:return "A: Open window  Y: Menu";case WIN_OPEN:return "A: Climb window  Y: Menu";case WIN_BROKEN:return "A: Climb  Y: Menu";default:return "A: Climb cleared window";}}
static float world_climb_cost(const Survival *s,int id){return world_edges[id]==EDGE_TALL_FENCE?36.f:world_is_fence(id)?24.f:15.f;}
static int world_climb_dest(const Survival *s,const unsigned char *g,int id,float x,float y,float *tx,float *ty){int a,b,c,d;if(!world_edge_valid(id,g)||!world_edge_cells(id,&a,&b,&c,&d))return 0;if((int)x==a&&(int)y==b){*tx=c+.5f;*ty=d+.5f;}else if((int)x==c&&(int)y==d){*tx=a+.5f;*ty=b+.5f;}else return 0;for(int i=0;i<s->nz;i++)if(s->z[i].hp>0&&s->z[i].down<=0&&s->z[i].floor==s->floor&&gap2(*tx,*ty,s->z[i].x,s->z[i].y)<.55f*.55f)return 0;return 1;}
static int world_climb_ready(const Survival *s,int id){return s->stamina>=world_climb_cost(s,id)&& (!world_is_fence(id)||(body_speed(&s->body)>.65f&&s->fatigue<90&&storage_weight(s,0)<=storage_cap(0)+.001f));}
static void world_climb_visual(const TimedAction *q,const Survival *s,const unsigned char *g,float x,float y,float *dx,float *dy){*dx=*dy=0;float tx,ty;if(q->type!=Q_WORLD||q->all!=WORLD_CLIMB||q->total<=0||!world_climb_dest(s,g,q->target,x,y,&tx,&ty))return;float t=fmaxf(0,fminf(1,1-q->left/q->total));float a=tx-x,b=ty-y;*dx=(a-b)*32*t;*dy=(a+b)*16*t-sinf(t*3.14159265f)*(world_edges[q->target]==EDGE_TALL_FENCE?58:world_is_fence(q->target)?34:18);}
static int world_start(TimedAction *q,Survival *s,const unsigned char *g,float x,float y,int alternate){int id=world_nearest(g,x,y),op=world_operation(s,id,alternate);if(op<0)return 0;if(!q_start(q,s,Q_WORLD,id,0))return 0;if(op==WORLD_CLIMB){float tx,ty;if(!world_climb_ready(s,id)){q_cancel(q,s);s->msg="Too exhausted or injured to climb";return 1;}if(!world_climb_dest(s,g,id,x,y,&tx,&ty)){q_cancel(q,s);s->msg="Landing blocked";return 1;}}q->all=op;q->total=q->left=op==WORLD_CLIMB?(world_edges[id]==EDGE_TALL_FENCE?2.8f:world_is_fence(id)?1.8f:1.2f):op==WORLD_CLEAR?1.5f:op==WORLD_SMASH?.7f:.9f;static const char *names[]={"Opening window","Closing window","Smashing window","Removing broken glass","Climbing"};s->msg=names[op];return 1;}
static void world_glass_wound(Survival *s){int p=randstep(s)%2?HAND_L:HAND_R;body_wound(&s->body,p,CUT,99);s->bleeding=body_bleed(&s->body);}
static void world_tick(TimedAction *q,Survival *s,const unsigned char *g,float *x,float *y,float dt,int walking,int running){if(q->type!=Q_WORLD)return;int id=q->target,op=q->all,a,b,c,d;if(s->dead||walking||running||s->hp<q->hp-.5f||world_nearest(g,*x,*y)!=id||!world_edge_cells(id,&a,&b,&c,&d)||!world_edge_valid(id,g)||world_operation(s,id,op==WORLD_CLOSE||op==WORLD_SMASH||op==WORLD_CLEAR)!=op){q_cancel(q,s);return;}q->hp=s->hp;q->left-=dt;if(q->left>0)return;memset(q,0,sizeof *q);
 switch(op){case WORLD_OPEN:s->windows[id]=WIN_OPEN;s->msg="Window opened";break;case WORLD_CLOSE:s->windows[id]=WIN_CLOSED;s->msg="Window closed";break;case WORLD_SMASH:s->windows[id]=WIN_BROKEN;if(!s->weapon)world_glass_wound(s);s->msg="Window smashed";break;case WORLD_CLEAR:s->windows[id]=WIN_CLEAR;if(!s->weapon&&randstep(s)%100<40)world_glass_wound(s);s->msg="Broken glass removed";break;case WORLD_CLIMB:{float tx,ty;if(!world_climb_ready(s,id)){s->msg="Too exhausted or injured to climb";break;}if(!world_climb_dest(s,g,id,*x,*y,&tx,&ty)){s->msg="Landing blocked";break;}s->stamina-=world_climb_cost(s,id);*x=tx;*y=ty;}s->nav_timer=0;if(world_edges[id]==EDGE_WINDOW&&s->windows[id]==WIN_BROKEN&&randstep(s)%100<50)world_glass_wound(s);s->msg=world_edges[id]==EDGE_TALL_FENCE?"Climbed tall fence":world_is_fence(id)?"Climbed fence":"Climbed through window";break;}
}
#endif
