#ifndef PZ_LIGHTING1010B_H
#define PZ_LIGHTING1010B_H
/* Room membership is the existing wall-separated approximation. Switches are
 * room controls, not a claim that every PC switch sprite is identified. */
static unsigned char room1010_lit[CELLS];
static void room1010_refresh(const int *rooms,int floor){
 memset(room1010_lit,0,sizeof room1010_lit);
 static unsigned char room_on[CELLS];memset(room_on,0,sizeof room_on);
 for(int i=0;i<U1010_CAP;i++){U1010 u=u1010[i];if(u.kind!=U1010_LIGHT||u.floor!=floor)continue;int x=u.x-ox,y=u.y-oy;if(x<0||y<0||x>=SIDE||y>=SIDE)continue;int r=rooms[y*SIDE+x];if(r>=0&&r<CELLS&&s28_power(surv.time,u.x,u.y))room_on[r]=1;}
 for(int i=0;i<CELLS;i++)if(rooms[i]>=0&&rooms[i]<CELLS)room1010_lit[i]=room_on[rooms[i]];
}
static int room1010_toggle(const int *rooms,double px,double py){
 int c=local_cell(px-ox,py-oy);if(c<0||rooms[c]<0||!s28_power(surv.time,(int)px,(int)py)){surv.msg="Room power unavailable";return 0;}
 room1010_refresh(rooms,surv.floor);int was=room1010_lit[c];if(was){for(int i=0;i<U1010_CAP;i++){U1010 *u=u1010+i;if(u->kind!=U1010_LIGHT||u->floor!=surv.floor)continue;int x=u->x-ox,y=u->y-oy;if(x>=0&&y>=0&&x<SIDE&&y<SIDE&&rooms[y*SIDE+x]==rooms[c])memset(u,0,sizeof *u);}}else{int i=u1010_find((int)px,(int)py,surv.floor,U1010_LIGHT,1);if(i<0){surv.msg="Room light state limit reached";return 0;}u1010[i].value=1;}
 room1010_refresh(rooms,surv.floor);surv.msg=was?"Room light off":"Room light on";return 1;
}
static float night1010(float time){float m=fmodf(480+time*6,1440);return m<360?.48f:m<480?.48f*(480-m)/120.f:m<1080?0:m<1200?.48f*(m-1080)/120.f:.48f;}
static float light1010_shade(float time,int lit,int visible,int flashlight,int dir,float dx,float dy){float n=night1010(time);if(!visible||n<=0)return n;if(lit)n*=.14f;if(flashlight){static const float sn[]={0,.70710678f,1,.70710678f,0,-.70710678f,-1,-.70710678f},cs[]={1,.70710678f,0,-.70710678f,-1,-.70710678f,0,.70710678f};float x=dx-dy,y=dx+dy,r=sqrtf(x*x+y*y);float dot=(x*sn[dir&7]-y*cs[dir&7])/fmaxf(1,r);float k=r<1.5f?1:dot>.70f?fmaxf(0,1-r/14):0;n*=1-k*.85f;}return n;}
static int weather1010_fog(float time){int day=(int)(time/240.f),minute=(480+(int)(time*6))%1440;return day%4==2&&minute>=300&&minute<540&&!weather_rain(time);}
#endif
