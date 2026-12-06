#ifndef PZ_MOVEMENT_H
#define PZ_MOVEMENT_H
#include <math.h>
#define SIDE 48
#define BLOCK_N 1
#define BLOCK_W 2
#define BLOCK_SOLID 4
#define DOOR_N 8
#define DOOR_W 16
// Radial deadzone: ignore center jitter and rescale the remaining travel.
static void pad_vector(int raw_x,int raw_y,int deadzone,float *dx,float *dy) {
    float x=(float)raw_x,y=-(float)raw_y;
    float r=sqrtf(x*x+y*y);
    *dx=0; *dy=0;
    if(r<=deadzone)return;
    float magnitude=fminf(1.f,(r-deadzone)/(156.f-deadzone));
    *dx=x/r*magnitude; *dy=y/r*magnitude;
}
/* Validate floating world coordinates before converting to integer indices. */
static int local_cell(float x,float y){
    if(!isfinite(x)||!isfinite(y)||x<0||y<0||x>=SIDE||y>=SIDE)return -1;
    return (int)y*SIDE+(int)x;
}
static int getflag(const unsigned char *g,int x,int y) {
    return (!g||x<0||y<0||x>=SIDE||y>=SIDE)?BLOCK_SOLID:g[y*SIDE+x];
}
static int step_ok(const unsigned char *g,float x,float y,float nx,float ny) {
    if(!g||local_cell(x,y)<0||local_cell(nx,ny)<0)return 0;
    int a=(int)floorf(x),b=(int)floorf(y),c=(int)floorf(nx),d=(int)floorf(ny);
    if(getflag(g,c,d)&BLOCK_SOLID)return 0;
    if(a!=c && (getflag(g,a>c?a:c,b)&(BLOCK_W|DOOR_W)))return 0;
    if(b!=d && (getflag(g,a,b>d?b:d)&(BLOCK_N|DOOR_N)))return 0;
    return 1;
}
static void move_player(const unsigned char *g,float *x,float *y,float dx,float dy) {
    if(!g||!x||!y||local_cell(*x,*y)<0||!isfinite(dx)||!isfinite(dy)||fabsf(dx)>SIDE||fabsf(dy)>SIDE)return;
    int n=(int)ceilf(fmaxf(fabsf(dx),fabsf(dy))*10.f); if(n<1)n=1;
    dx/=n;dy/=n;
    for(int i=0;i<n;i++){
        if(step_ok(g,*x,*y,*x+dx,*y))*x+=dx;
        if(step_ok(g,*x,*y,*x,*y+dy))*y+=dy;
    }
}
// Find the nearest door edge on the player's current square or the square
// across that edge. Door presence is immutable; grid holds closed state.
static int toggle_door(unsigned char *g,const unsigned char *original,float x,float y) {
    if(!g||!original||local_cell(x,y)<0)return 0;
    int a=(int)floorf(x), b=(int)floorf(y),best=-1,bit=0;
    float dist=0.85f*0.85f;
    for(int k=0;k<4;k++) {
        int tx=a+(k==3),ty=b+(k==1);
        int d=k<2?DOOR_N:DOOR_W;
        if(tx<0||ty<0||tx>=SIDE||ty>=SIDE)continue;
        if((d==DOOR_N&&ty==0)||(d==DOOR_W&&tx==0))continue;
        int i=ty*SIDE+tx;
        if(!(original[i]&d))continue;
        // Do not toggle a doorway with a separate hard wall on its edge.
        if(g[i]&(d==DOOR_N?BLOCK_N:BLOCK_W))continue;
        float ex=tx+(d==DOOR_N?0.5f:0.f),ey=ty+(d==DOOR_W?0.5f:0.f);
        float q=(x-ex)*(x-ex)+(y-ey)*(y-ey);
        if(q<dist){dist=q;best=i;bit=d;}
    }
    if(best<0)return 0;
    g[best]^=bit;
    return (g[best]&bit)?-1:1;
}
#endif
