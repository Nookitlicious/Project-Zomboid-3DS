#ifndef PZ_SAFEHOUSE22_H
#define PZ_SAFEHOUSE22_H
/* A nearby standing zombie may batter a barricade separating it from the
 * player. Four seconds of uninterrupted contact remove a board. No injury
 * is caused by this action, and the underlying closed door/window remains. */
typedef struct {int target[ZMAX];float progress[ZMAX];} BoardPressure;
static void pressure_reset(BoardPressure *p){door11e_valid=0;for(int i=0;i<ZMAX;i++){p->target[i]=-1;p->progress[i]=0;door11e_target[i]=-1;}}
static int pressure_edge(const Survival *s,const unsigned char *g,const Enemy *e,float x,float y){
 if(s->floor||e->floor||e->hp<=0||e->down>0||e->crawler||gap2(x,y,e->x,e->y)>36.f)return -1;
 int a=(int)e->x,b=(int)e->y,best=-1;float near=.85f*.85f;
 for(int k=0;k<4;k++){int tx=a+(k==3),ty=b+(k==1),o=k>=2,id=(ty*SIDE+tx)*2+o;if(tx<0||ty<0||tx>=SIDE||ty>=SIDE||(!s->boards[id]&&world_edges[id]!=EDGE_WINDOW&&!(getflag(g,tx,ty)&(o?DOOR_W:DOOR_N))))continue;
  int u,v,nx,ny;if(!world_edge_cells(id,&u,&v,&nx,&ny))continue;
  int across=o?((e->x<tx)!=(x<tx)):((e->y<ty)!=(y<ty));if(!across)continue;
  float ex=tx+(o?0:.5f),ey=ty+(o?.5f:0),d=gap2(e->x,e->y,ex,ey);
  if(d<near&&!reach(g,e->x,e->y,x,y)){best=id;near=d;}
 }return best;
}
static int pressure_tick(BoardPressure *p,Survival *s,const unsigned char *g,float x,float y,float dt){int broken=0;
 for(int i=0;i<s->nz;i++){Enemy *e=&s->z[i];int id=s->stagger[i]>0?-1:pressure_edge(s,g,e,x,y);if(s==&surv&&s->alert29[i]<=0&&!s->sensed29[i]&&gap2(x,y,e->x,e->y)>9.f)id=-1;
 if(s==&surv&&g==sim_grid&&!s->floor&&!e->floor&&e->hp>0&&e->down<=0&&!e->crawler&&s->stagger[i]<=0){int plan=door11e_target[i],c=local_cell(e->x,e->y);if(plan>=0&&plan<CELLS*2&&c>=0){int a,b,nx,ny;if(world_edge_cells(plan,&a,&b,&nx,&ny)&&((c==b*SIDE+a)||(c==ny*SIDE+nx))&&(g[plan/2]&(plan%2?DOOR_W:DOOR_N))){float ex=a+(plan%2?0:.5f),ey=b+(plan%2?.5f:0);if(gap2(e->x,e->y,ex,ey)<.85f*.85f)id=plan;}}}
 if(id<0||id!=p->target[i]){p->target[i]=id;p->progress[i]=0;}if(id<0)continue;p->progress[i]+=dt;e->moving=0;e->dir=char_direction((x-e->x)-(y-e->y),(x-e->x)+(y-e->y));if(p->progress[i]>=4.f&&s->boards[id]){p->progress[i]=0;s->boards[id]--;s->nav_timer=0;broken++;}
 else if(!s->boards[id]&&world_edges[id]!=EDGE_WINDOW&&p->progress[i]>=7.f&&s==&surv&&g==sim_grid){if(g12_destroy_door111(id)){broken++;p->progress[i]=0;}}
 else if(!s->boards[id]&&world_edges[id]==EDGE_WINDOW&&world_edge_valid(id,g)){
  if(s->windows[id]==WIN_CLOSED&&p->progress[i]>=5.f&&l15_edge_available(id)){s->windows[id]=WIN_BROKEN;p->progress[i]=0;s->nav_timer=0;broken++;}
  else if(s->windows[id]!=WIN_CLOSED&&p->progress[i]>=1.6f){float tx,ty;int a,b,c,d;if(world_edge_cells(id,&a,&b,&c,&d)){int on=(int)e->x==a&&(int)e->y==b;tx=(on?c:a)+.5f;ty=(on?d:b)+.5f;if(gap2(x,y,tx,ty)>.4f*.4f){int occupied=0;for(int j=0;j<s->nz;j++)if(j!=i&&s->z[j].hp>0&&s->z[j].floor==e->floor&&gap2(tx,ty,s->z[j].x,s->z[j].y)<.4f*.4f)occupied=1;if(!occupied){e->x=tx;e->y=ty;e->attack=.7f;p->progress[i]=0;s->nav_timer=0;}}}}
 }}
 if(broken)s->msg="Zombie broke an entrance or damaged a barricade";return broken;
}
#endif
