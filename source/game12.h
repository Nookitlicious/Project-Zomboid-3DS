#ifndef PZ_GAME12_H
#define PZ_GAME12_H
#include "survival.h"
#include "save.h"
#include "world_view.h"
#include "interactions.h"
#include "projects23.h"
#define G12_CAP 8192
/* Global sparse state, independent of texture/cache residency. One prototype
 * population record per visited microchunk; no region saves during movement. */
typedef struct {int x,y;unsigned used;Enemy enemy;Loot loot;uint8_t doors[100];uint8_t present,has_loot;} G12Record;
static G12Record records[G12_CAP];static unsigned record_count,record_full;
static Survival surv;static uint8_t sim_grid[CELLS],sim_base[4][CELLS],sim_meta[4][CELLS];static int ox,oy,sim_valid;static int zombie_ids[ZMAX],loot_ids[LMAX];static int game_loaded,game_screen,game_tab,game_row,job_pick,trait_pick=1,zoom_step=1;static unsigned game_seed,trait_mask;static char create_name[25]="Survivor";static int create_outfit,save_slot,create_appearance25;
#include "legacy15.h"
#include "compat16.h"
#include "utility1010b.h"
#include "survival28_state.h"
/* Preserve the original 0..4 save indices. Wider steps are appended. */
#define ZOOM_COUNT 8
static float camera_zoom(void){static const float z[]={.85f,1.f,1.15f,1.3f,1.5f,.70f,.60f,.50f};return z[zoom_step>=0&&zoom_step<ZOOM_COUNT?zoom_step:1];}
static void zoom_adjust(int d){static const int order[]={7,6,5,0,1,2,3,4};int i=0;while(i<ZOOM_COUNT-1&&order[i]!=zoom_step)i++;i+=d;zoom_step=order[i<0?0:i>=ZOOM_COUNT?ZOOM_COUNT-1:i];}
static unsigned g12_hash(int x,int y){return ((unsigned)x*0x9e3779b1u^(unsigned)y*0x85ebca6bu)&(G12_CAP-1);}
static G12Record *g12_get(int x,int y,int make){unsigned k=g12_hash(x,y);for(unsigned i=0;i<G12_CAP;i++,k=(k+1)&(G12_CAP-1)){G12Record *r=&records[k];if(r->used){if(r->x==x&&r->y==y)return r;}else{if(!make)return NULL;if(record_count>=G12_CAP*3/4){record_full=1;return NULL;}memset(r,0,sizeof *r);r->used=1;r->x=x;r->y=y;record_count++;return r;}}if(make)record_full=1;return NULL;}
static unsigned g12_rand(unsigned *v){*v=*v*1664525u+1013904223u;return *v;}
/* Container IDs are exported World12 metadata, not building/room IDs.
 * Filter the original weights to avoid cross-category surprises. Keep existing
 * registry order/hash and existing generated records intact. */
static int loot109b_allowed(int kind,int item){
 switch(kind){
 case 1:return item==WATER||item==FOOD||item==ORANGE||item==RAW_EGG||item==BREAD||item==CHEESE||item==SANDWICH||item==POTATO||item==CARROT||item==CABBAGE;
 case 2:return item==MED||item==CLOTH||item==PAINKILLERS||item==DISINFECTANT||item==SPLINT;
 case 3:return item==JACKET||item==PACK||item==SHEET||item==CLOTH;
 case 4:return item==WATER||item==EMPTY_BOTTLE||item==CHOC||item==FOOD||item==TUNA||item==OPENER||item==BREAD||item==POTATO||item==CARROT||item>=ITEMS_V3&&item<ITEMS_BUILTIN;
 case 5:return item==AXE||item==BAT||item==CLOTH||item==TORCH||item==BATTERY||item==PLANK||item==NAILS||item==HAMMER||item==SEEDS||item==TROWEL||item==SAW||item==SCREWDRIVER||item==TWINE;
 case 6:return item==FOOD||item==WATER||item==PACK||item==TORCH||item==BATTERY||item==CHOC||item==ORANGE||item==PAINKILLERS||item==SHEET||item==OPENER||item==TUNA||item==EMPTY_BOTTLE||item>=ITEMS_V3&&item<ITEMS_BUILTIN;
 default:return 0;
 }
}
static int l15_weighted_loot(unsigned *rng,int kind){
 static const unsigned weights[6][ITEMS_V3]=PZ_LOOT_WEIGHTS;
 if(kind<1||kind>6)return -1;
 /* Preserve a small share of fully functional built-in supplies while prioritizing original weighted pools. */
 int staple=(g12_rand(rng)>>16)%8==0;
 if(!staple&&cat27_ready()){int rare=(g12_rand(rng)>>16)%12==0;int item=cat27_pick(kind-1,g12_rand(rng),rare);if(item>=0)return item;}
 if(!staple&&!cat27_ready()&&cat11_ready()&&cat11_loot_len[kind-1]){int item=cat11_pick_loot(kind,g12_rand(rng));if(item>=ITEMS_BUILTIN&&item<ITEMS&&cat109[item-ITEMS_BUILTIN].usable)return item;}
 if(!staple&&!cat27_ready()&&CAT109_COUNT&&cat109_bucket_len[kind-1]&&(g12_rand(rng)>>16)%4!=0){unsigned j=g12_rand(rng)%cat109_bucket_len[kind-1];return ITEMS_BUILTIN+cat109_bucket[cat109_bucket_start[kind-1]+j];}
 unsigned total=0,w[ITEMS_BUILTIN];for(int i=0;i<ITEMS_BUILTIN;i++){w[i]=loot109b_allowed(kind,i)?(i<ITEMS_V3?weights[kind-1][i]:350):0;total+=w[i];}
 if(!total){for(int i=0;i<ITEMS_BUILTIN;i++){w[i]=loot109b_allowed(kind,i);total+=w[i];}}
 if(!total)return -1;unsigned r=(unsigned)(((uint64_t)g12_rand(rng)*total)>>32);for(int i=0;i<ITEMS_BUILTIN;i++){if(r<w[i])return i;r-=w[i];}return -1;
}
#include "catalog29.h"
#include "loot26.h"
/* Additional items are stored in the existing persistent overlay, only when a
 * chunk is first seeded. Keep at least half the overlay free for player drops. */
static int loot1011_extra(const W10Chunk *c,const Loot *primary,unsigned rng,int count){
 int added=0;if(!primary->container||count<=0)return 0;
 int free=0;for(int i=0;i<L15_LOOT;i++)free+=!legacy15.loot[i].used;
 for(int k=0;k<count&&free>L15_LOOT/2;k++){
  int slot=-1;for(int i=0;i<L15_LOOT;i++)if(!legacy15.loot[i].used){slot=i;break;}if(slot<0)break;
  int kind=l15_weighted_loot(&rng,primary->container);if(kind<0)break;
  Loot l=*primary;l.x+=c->x*10;l.y+=c->y*10;l.fx+=c->x*10;l.fy+=c->y*10;l.kind=kind;l.condition=kind==BAT?PZ_BAT_COND:kind==AXE?PZ_AXE_COND:0;
  legacy15.loot[slot]=(L15Loot){1,l};added++;free--;
 }return added;
}
static int loot1015_other(const W10Chunk *c,const Loot *primary,unsigned rng){
 int free=0,n=0;for(int i=0;i<L15_LOOT;i++)free+=!legacy15.loot[i].used;
 int limit=surv.loot_rarity==2?2:surv.loot_rarity==1?1:0,start=(int)(g12_rand(&rng)%400);
 for(int k=0;k<400&&n<limit&&free>L15_LOOT/2;k++){
  int a=(start+k*37)%400,z=a/100,b=a%100,kind=(c->meta[a]>>2)&7,x=b%10,y=b/10;
  if(!kind||kind>6||(primary->floor==z&&primary->fx==x&&primary->fy==y))continue;
  for(int d=0;d<4;d++){int nx=x+sx4[d],ny=y+sy4[d];if(nx<0||nx>=10||ny<0||ny>=10)continue;int i=z*100+ny*10+nx,edge=nx!=x?(c->grid[nx>x?i:a]&(BLOCK_W|DOOR_W)):(c->grid[ny>y?i:a]&(BLOCK_N|DOOR_N));if(c->grid[i]&BLOCK_SOLID||edge)continue;
   int item=l15_weighted_loot(&rng,kind);if(item<0)break;int slot=0;while(slot<L15_LOOT&&legacy15.loot[slot].used)slot++;if(slot>=L15_LOOT)return n;
   Loot l={.x=c->x*10+nx,.y=c->y*10+ny,.fx=c->x*10+x,.fy=c->y*10+y,.kind=item,.container=kind,.floor=z,.condition=item==BAT?PZ_BAT_COND:item==AXE?PZ_AXE_COND:0};legacy15.loot[slot]=(L15Loot){1,l};n++;free--;break;
  }
 }return n;
}
/* Population is selected once for each new chunk. Existing zombie records are
 * never respawned or deleted. High retains a full chunk chance; normal favors
 * developed tiles, low is sparse and peaceful is truly empty. */
static int population29(int difficulty,unsigned roll,int developed){if(difficulty==3)return 0;unsigned chance=difficulty==2?100:difficulty==0?(developed?45:20):(developed?100:70);return (roll>>16)%100<chance;}
static G12Record *g12_seed(const W10Chunk *c,double px,double py){G12Record *r=g12_get(c->x,c->y,0);if(r)return r;int walk=0;for(int i=0;i<400;i++)if(!(c->grid[i]&4)){walk=1;break;}if(!walk)return NULL;r=g12_get(c->x,c->y,1);if(!r)return NULL;unsigned rng=game_seed^(unsigned)c->x*0x9e3779b1u^(unsigned)c->y*0x85ebca6bu;int start=g12_rand(&rng)%100;
 int developed=0;for(int a=0;a<100;a++)developed|=!!(c->meta[a]&1)||!!(c->grid[a]&(DOOR_N|DOOR_W));if(population29(surv.difficulty,rng,developed))for(int k=0;k<100;k++){int a=(start+k*37)%100;if(c->grid[a]&4)continue;float x=a%10+.5f,y=a/10+.5f;if(fabs(c->x*10+x-px)+fabs(c->y*10+y-py)<5)continue;r->enemy=(Enemy){.x=x,.y=y,.home_x=x,.home_y=y,.hp=2,.dir=4};r->present=1;break;}
 if(CAT109_COUNT){loot26_mark_chunk((unsigned)(r-records));return r;}
 /* Legacy no-registry fixture mode: one deterministic loot record per chunk, preferring exported furniture.
  * Category-specific pools are from the legacy supported item subset. */
 static const int pool[]={EMPTY_BOTTLE,CLOTH,CHOC,BATTERY,CRISPS,CRACKERS};
 if(surv.loot_rarity==0&&(rng>>16)%3==0)return r;
 for(int k=0;k<400;k++){int a=(start+k*37)%400,z=a/100,b=a%100,kind=(c->meta[a]>>2)&7;if(!kind)continue;int x=b%10,y=b/10;for(int d=0;d<4;d++){int nx=x+sx4[d],ny=y+sy4[d];if(nx<0||ny<0||nx>=10||ny>=10)continue;int n=z*100+ny*10+nx;int edge=(nx>x?c->grid[n]:c->grid[a])&(BLOCK_W|DOOR_W);if(nx==x)edge=(ny>y?c->grid[n]:c->grid[a])&(BLOCK_N|DOOR_N);if(c->grid[n]&4||edge)continue;int item=l15_weighted_loot(&rng,kind);if(item<0)continue;r->loot=(Loot){.x=nx,.y=ny,.kind=item,.container=kind,.fx=x,.fy=y,.condition=item==BAT?PZ_BAT_COND:item==AXE?PZ_AXE_COND:0,.floor=z};r->has_loot=1;loot1011_extra(c,&r->loot,rng^0xd1b54a35u,surv.loot_rarity);loot1015_other(c,&r->loot,rng^0x74b18c29u);return r;}}
 for(int k=0;k<100;k++){int a=(start+k*37)%100;if(c->grid[a]&4)continue;int item=pool[g12_rand(&rng)%(sizeof pool/sizeof *pool)];r->loot=(Loot){.x=a%10,.y=a/10,.kind=item,.condition=item==BAT?PZ_BAT_COND:item==AXE?PZ_AXE_COND:0};r->has_loot=1;break;}return r;}
static int g12_flags(const W10Chunk *c,int a){G12Record *r=g12_get(c->x,c->y,0);unsigned v=r?((r->doors[a/4]>>((a%4)*2))&3):0;return c->grid[a]^(((v&1?DOOR_N:0)|(v&2?DOOR_W:0))&c->grid[a]);}
/* Bounded corpse loot; existing stable overlay IDs and save layout are reused.
 * Bodies on the same tile/floor share one container. No reroll on revisit. */
static int corpse12_item(int x,int y,int floor,int kind){
 if(surv.nl>=LMAX||kind<0||kind>=ITEMS)return 0;int slot=-1;for(int i=0;i<L15_LOOT;i++)if(!legacy15.loot[i].used){int ref=0;for(int j=0;j<surv.nl;j++)ref|=loot_ids[j]==-i-1;if(!ref){slot=i;break;}}if(slot<0)return 0;
 Loot local={.x=x,.y=y,.kind=kind,.floor=floor,.container=7,.fx=x,.fy=y,.condition=kind==BAT?PZ_BAT_COND:kind==AXE?PZ_AXE_COND:0},global=local;global.x+=ox;global.y+=oy;global.fx+=ox;global.fy+=oy;legacy15.loot[slot]=(L15Loot){1,global};int k=surv.nl++;surv.l[k]=local;loot_ids[k]=-slot-1;return 1;
}
static int corpse11_pool(int bucket,unsigned *seed,int fallback){if(bucket<0||bucket>=6)return fallback;if(cat27_ready()){int item=cat27_pick(bucket,g12_rand(seed),0);return item>=0?item:fallback;}if(!cat109_bucket_len[bucket])return fallback;unsigned j=(g12_rand(seed)>>16)%cat109_bucket_len[bucket];int k=ITEMS_BUILTIN+cat109_bucket[cat109_bucket_start[bucket]+j];return k>=ITEMS_BUILTIN&&k<ITEMS&&cat109[k-ITEMS_BUILTIN].usable?k:fallback;}
static int corpse1010_drop(const Enemy *e,const G12Record *r){
 if(e->former||e->hp>0||r->enemy.hp<=0||surv.nl>=LMAX||e->floor<0||e->floor>3)return 0;
 int x=(int)e->x,y=(int)e->y;if(x<0||y<0||x>=SIDE||y>=SIDE||ox+x<0||oy+y<0)return 0;
 unsigned seed=game_seed^(unsigned)r->x*0x9e3779b1u^(unsigned)r->y*0x85ebca6bu;
 static const int clothes[]={CLOTH,CLOTH,JACKET,SHEET},personal[]={MED,PAINKILLERS,CHOC,TORCH,BATTERY,EMPTY_BOTTLE};int clothing=clothes[(g12_rand(&seed)>>16)%4];if((g12_rand(&seed)>>16)%3!=0)clothing=corpse11_pool(2,&seed,clothing);int n=corpse12_item(x,y,e->floor,clothing);
 if(n){int kind=personal[(g12_rand(&seed)>>16)%6];if((g12_rand(&seed)>>16)%3==0)kind=corpse11_pool(1,&seed,kind);n+=corpse12_item(x,y,e->floor,kind);if((g12_rand(&seed)>>16)%8==0)n+=corpse12_item(x,y,e->floor,(g12_rand(&seed)>>16)%2?PACK:BAT);}return n;
}
static void g12_commit(void){if(!sim_valid)return;c16_commit();for(int i=0;i<surv.nz;i++){G12Record *r=&records[zombie_ids[i]];Enemy e=surv.z[i];corpse1010_drop(&e,r);e.x+=ox-r->x*10;e.y+=oy-r->y*10;e.home_x+=ox-r->x*10;e.home_y+=oy-r->y*10;r->enemy=e;}for(int i=0;i<surv.nl;i++){int id=loot_ids[i];if(id>=LOOT26_ID_BASE){loot26_commit_row(id,&surv.l[i]);}else if(id<0){L15Loot *r=&legacy15.loot[-id-1];if(surv.l[i].used)r->used=0;else r->item.age=surv.l[i].age;}else{G12Record *r=&records[id];r->loot.used=surv.l[i].used;r->loot.age=surv.l[i].age;}}}
static void g12_sync(double px,double py){g12_commit();int oldox29=ox,oldoy29=oy;ox=(int)px-24;oy=(int)py-24;memset(sim_base,4,sizeof sim_base);memset(sim_grid,4,sizeof sim_grid);memset(floor_grid,4,sizeof floor_grid);memset(floor_live,4,sizeof floor_live);memset(sim_meta,0,sizeof sim_meta);stair_n=0;int oldn=surv.nz,oldids[ZMAX];float oldwind[ZMAX],oldstagger[ZMAX],oldalert29[ZMAX],oldx29[ZMAX],oldy29[ZMAX];memcpy(oldalert29,surv.alert29,sizeof oldalert29);memcpy(oldx29,surv.lastx29,sizeof oldx29);memcpy(oldy29,surv.lasty29,sizeof oldy29);memset(surv.alert29,0,sizeof surv.alert29);memset(surv.sensed29,0,sizeof surv.sensed29);memcpy(oldids,zombie_ids,sizeof oldids);memcpy(oldwind,surv.windup,sizeof oldwind);memcpy(oldstagger,surv.stagger,sizeof oldstagger);surv.nz=surv.nl=0;memset(surv.windup,0,sizeof surv.windup);memset(surv.stagger,0,sizeof surv.stagger);
 for(int i=0;i<W10_CHUNKS;i++){W10Chunk *c=&chunks[i];if(c->state!=2)continue;int bx=c->x*10-ox,by=c->y*10-oy;if(bx>=SIDE||by>=SIDE||bx+10<=0||by+10<=0)continue;G12Record *r=NULL;if(game_loaded&&abs(c->x-(int)px/10)<=2&&abs(c->y-(int)py/10)<=2)r=g12_seed(c,px,py);else r=g12_get(c->x,c->y,0);
 for(int z=0;z<4;z++)for(int y=0;y<10;y++)for(int x=0;x<10;x++){int a=bx+x,b=by+y;if(a<0||b<0||a>=SIDE||b>=SIDE)continue;int dst=b*SIDE+a,src=z*100+y*10+x;sim_base[z][dst]=c->grid[src];sim_meta[z][dst]=c->meta[src];int v=g12_flags(c,src);if(!z)sim_grid[dst]=v;else{floor_grid[z-1][dst]=c->grid[src];floor_live[z-1][dst]=v;}int dx=c->links[src*4],dy=c->links[src*4+1];if(z<3&&dx!=127&&dy!=127&&a+dx>=0&&a+dx<SIDE&&b+dy>=0&&b+dy<SIDE&&stair_n<FLOOR_LINKS)stairs[stair_n++]=(StairLink){z,a,b,a+dx,b+dy};}
 if(!r)continue;int id=r-records;if(r->present&&surv.nz<ZMAX){Enemy e=r->enemy;e.x+=bx;e.y+=by;e.home_x+=bx;e.home_y+=by;if(e.x>=1&&e.x<SIDE-1&&e.y>=1&&e.y<SIDE-1&&fabs(e.x-24)<19&&fabs(e.y-24)<19){int k=surv.nz++;surv.z[k]=e;zombie_ids[k]=id;for(int j=0;j<oldn;j++)if(oldids[j]==id){surv.windup[k]=oldwind[j];surv.stagger[k]=oldstagger[j];surv.alert29[k]=oldalert29[j];surv.lastx29[k]=oldx29[j]+oldox29-ox;surv.lasty29[k]=oldy29[j]+oldoy29-oy;break;}}}
 if(r->has_loot&&(!r->loot.used||r->loot.container)&&surv.nl<LMAX){Loot l=r->loot;l.x+=bx;l.y+=by;l.fx+=bx;l.fy+=by;if(l.x>=0&&l.x<SIDE&&l.y>=0&&l.y<SIDE){int k=surv.nl++;surv.l[k]=l;loot_ids[k]=id;}}}
 floors_ready=floor_live_ready=1;l15_bind();c16_bind();surv.nav_timer=0;sim_valid=1;loot26_invalidate();loot26_near(px,py);}
static int g12_tile(int x,int y,int z,int *meta){if(x<0||y<0||z<0||z>3)return -1;W10Chunk *c=w10_find(chunks,W10_CHUNKS,x/10,y/10);if(!c||c->state!=2)return -1;int a=z*100+(y%10)*10+x%10;if(meta)*meta=c->meta[a];int v=g12_flags(c,a);if(!z)for(int i=0;i<compat16.nb;i++){C16Built b=compat16.b[i];if(b.x==x&&b.y==y&&b.kind!=BUILT_FLOOR)v|=b.orient?BLOCK_W:BLOCK_N;}return v;}
static int g12_force_door11(int id){if(id<0||id>=CELLS*2||surv.floor||surv.boards[id])return 0;int i=id/2,bit=id%2?DOOR_W:DOOR_N;if(!(sim_grid[i]&bit)||!(sim_base[0][i]&bit)||(sim_grid[i]&(id%2?BLOCK_W:BLOCK_N)))return 0;int wx=ox+i%SIDE,wy=oy+i/SIDE;if(wx<0||wy<0)return 0;G12Record *r=g12_get(wx/10,wy/10,0);if(!r||!l15_edge_available(id))return 0;int a=(wy%10)*10+wx%10;r->doors[a/4]^=(id%2?2:1)<<((a%4)*2);sim_grid[i]&=~bit;lock12_unlock(id);surv.nav_timer=0;return 1;}
static int g12_destroy_door111(int id){if(!g12_force_door11(id))return 0;int slot=l15_local_edge(id,0);if(slot<0)return 0;legacy15.edge[slot].used=3;legacy15.edge[slot].window=legacy15.edge[slot].curtain=legacy15.edge[slot].boards=0;destroyed111[id]=1;return 1;}
static int g12_door(double px,double py){int z=surv.floor;float x=px-ox,y=py-oy;unsigned char *g=z?floor_live[z-1]:sim_grid;static uint8_t before[CELLS];memcpy(before,g,CELLS);int d=toggle_door(g,sim_base[z],x,y);if(!d)return 0;for(int i=0;i<CELLS;i++)if(g[i]!=before[i]){int edge=i*2+!!((g[i]^before[i])&DOOR_W),pc=local_cell(x,y);if(!z&&destroyed111[edge]){g[i]=before[i];surv.msg="Door destroyed";return -2;}if(d>0&&lock12_initial(edge,z,0)&&pc>=0&&!(sim_meta[z][pc]&1)){g[i]=before[i];surv.msg="Door locked - try another entrance";return -2;}if(!z&&((((g[i]^before[i])&DOOR_N)&&surv.boards[i*2])||(((g[i]^before[i])&DOOR_W)&&surv.boards[i*2+1]))){g[i]=before[i];surv.msg="Door barricaded";return -2;}int wx=ox+i%SIDE,wy=oy+i/SIDE;G12Record *r=g12_get(wx/10,wy/10,0);W10Chunk *c=w10_find(chunks,W10_CHUNKS,wx/10,wy/10);if(!r&&c&&c->state==2)r=g12_seed(c,px,py);if(!r){g[i]=before[i];return 0;}int a=z*100+(wy%10)*10+wx%10,bit=(g[i]^before[i])&DOOR_N?1:2;r->doors[a/4]^=bit<<((a%4)*2);if(d>0&&!z&&lock12_exterior(edge,z))lock12_unlock(edge);surv.nav_timer=0;return d;}return 0;}
static int g12_stair(double *px,double *py){int x=(int)*px,y=(int)*py,z=surv.floor;W10Chunk *c=w10_find(chunks,W10_CHUNKS,x/10,y/10);if(!c||c->state!=2)return 0;int a=z*100+(y%10)*10+x%10;for(int down=0;down<2;down++){int dx=c->links[a*4+down*2],dy=c->links[a*4+down*2+1],f=z+(down?-1:1);if(dx==127||dy==127||f<0||f>3)continue;int flag=g12_tile(x+dx,y+dy,f,NULL);if(flag>=0&&!(flag&4)){*px=x+dx+.5;*py=y+dy+.5;surv.floor=f;surv.nav_timer=0;return 1;}}return 0;}
/* Original fixtures.h cardinal and diagonal reach, on the loaded global window.
 * A solid fixture is reachable at its edge, but never via a solid corner. */
static int g109_edge(const unsigned char *g,int a,int b,int c,int d){
 if(!g||a<0||b<0||c<0||d<0||a>=SIDE||b>=SIDE||c>=SIDE||d>=SIDE||abs(a-c)+abs(b-d)!=1)return 0;
 if(g12_tile(ox+a,oy+b,surv.floor,NULL)<0||g12_tile(ox+c,oy+d,surv.floor,NULL)<0)return 0;
 return a!=c?!(getflag(g,a>c?a:c,b)&(BLOCK_W|DOOR_W)):!(getflag(g,a,b>d?b:d)&(BLOCK_N|DOOR_N));
}
static int g109_water_near(double px,double py){
 int z=surv.floor,a=(int)floor(px)-ox,b=(int)floor(py)-oy;if(a<0||b<0||a>=SIDE||b>=SIDE)return 0;
 const unsigned char *g=level_grid(sim_grid,z);if(!g||getflag(g,a,b)&BLOCK_SOLID)return 0;
 for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
 int c=a+dx,d=b+dy,m=0;if(c<0||d<0||c>=SIDE||d>=SIDE||g12_tile(ox+c,oy+d,z,&m)<0||!(m&2))continue;
 if(!dx&&!dy)return 1;
 if(!dx||!dy){if(g109_edge(g,a,b,c,d))return 1;continue;}
 if(gap2(px-ox,py-oy,c+.5f,d+.5f)>2.25f)continue;
 if((!(getflag(g,c,b)&BLOCK_SOLID)&&g109_edge(g,a,b,c,b)&&g109_edge(g,c,b,c,d))||(!(getflag(g,a,d)&BLOCK_SOLID)&&g109_edge(g,a,b,a,d)&&g109_edge(g,a,d,c,d)))return 1;
 }return 0;
}
static int g109_water_use(double px,double py,int refill,unsigned selected){
 if(surv.dead||!g109_water_near(px,py)){surv.msg="No water source in reach";return 0;}
 if(!refill){if(surv.thirst>=99){surv.msg="Already hydrated";return 0;}surv.thirst=fminf(100,surv.thirst+35);surv.msg="Drank from water source";return 1;}
 int i=inv_find(&surv,selected);if(i>=0&&surv.items[i].kind==WATER){surv.msg="Selected bottle already full";return 0;}if(i>=0&&surv.items[i].kind==EMPTY_BOTTLE){if(inv_convert(&surv,selected,WATER)){surv.msg="Bottle filled";return 1;}surv.msg="Not enough carrying capacity";return 0;}
 for(i=0;i<surv.item_count;i++)if(surv.items[i].kind==EMPTY_BOTTLE&&inv_convert(&surv,surv.items[i].id,WATER)){surv.msg="Bottle filled";return 1;}
 surv.msg=surv.bag[EMPTY_BOTTLE]?"Not enough carrying capacity":"Need an empty bottle";return 0;
}
static int g12_water(double px,double py){return g109_water_use(px,py,0,0);}
/* Global stair state survives local window rebasing. Coordinates advance only
 * along the actual link while the stick is held; reverse returns to the entry. */
static struct {int active,from,to;double ax,ay,bx,by;float t;} stair109;
static void stair109_reset(void){memset(&stair109,0,sizeof stair109);}
static float stair109_height(void){return stair109.active?stair109.from+(stair109.to-stair109.from)*stair109.t:surv.floor;}
static int stair109_walkable(double x,double y,int z){int f=g12_tile((int)floor(x),(int)floor(y),z,NULL);return f>=0&&!(f&BLOCK_SOLID);}
static int stair109_step(double *px,double *py,float dx,float dy,int allow_start){
 if(!stair109.active){int nf;float nx,ny;if(!allow_start||!stairs_walk(sim_grid,surv.floor,*px-ox,*py-oy,dx,dy,&nf,&nx,&ny)||!stair109_walkable(ox+nx,oy+ny,nf))return 0;
 stair109.active=1;stair109.from=surv.floor;stair109.to=nf;stair109.ax=*px;stair109.ay=*py;stair109.bx=ox+nx;stair109.by=oy+ny;stair109.t=0;
 }
 double vx=stair109.bx-stair109.ax,vy=stair109.by-stair109.ay;float len=hypot(vx,vy);if(len<.01f){stair109_reset();return 0;}
 float along=(dx*vx+dy*vy)/len,across=(dx*vy-dy*vx)/len;if(fabsf(along)<.0001f||fabsf(along)<fabsf(across))return 1;
 if(!stair109_walkable(along>0?stair109.bx:stair109.ax,along>0?stair109.by:stair109.ay,along>0?stair109.to:stair109.from)){surv.msg="Stair landing blocked or not loaded";return 1;}
 /* A bounded walking speed even during fast-forward or sprint. */
 float step=fmaxf(-.10f,fminf(.10f,along*.65f/len));stair109.t=fmaxf(0,fminf(1,stair109.t+step));
 *px=stair109.ax+vx*stair109.t;*py=stair109.ay+vy*stair109.t;
 if(stair109.t>=1){surv.floor=stair109.to;surv.nav_timer=0;stair109_reset();}else if(stair109.t<=0&&along<0){surv.floor=stair109.from;stair109_reset();}return 1;
}

static void g12_use(int i){if(i<0||i>=surv.item_count)return;int k=surv.items[i].kind;if(k==PACK)equip_pack(&surv);else if(k==BAT||k==AXE){if(equip_hand(&surv,k,0))surv.msg="Weapon changed";}else if(k==JACKET){surv.jacket^=1;surv.msg="Clothing changed";}else if(k==CLOTH){if(inv_convert(&surv,surv.items[i].id,MED))surv.msg="Bandage crafted";}else if(k==TORCH)surv_light(&surv);else if(k==BATTERY)surv_battery(&surv,surv.items[i].id);else surv_use(&surv,k);}
static void starting_xp11(Survival *s,int skill,float amount){s->xp[skill]=fminf(10000.f,s->xp[skill]+amount);}
static void apply_background(Survival *s,int job,int trait){s->occupation=job;s->trait=trait;if(job==1)starting_xp11(s,XP_CRAFT,300);if(job==2){starting_xp11(s,XP_AIM,150);starting_xp11(s,XP_RELOAD,75);starting_xp11(s,XP_MELEE,75);inv_add(s,PISTOL);for(int i=0;i<6;i++)inv_add(s,AMMO);}if(job==3){starting_xp11(s,XP_FARM,300);inv_add(s,SEEDS);inv_add(s,TROWEL);}if(job==4){starting_xp11(s,XP_FIRST_AID,300);inv_add(s,MED);inv_add(s,DISINFECTANT);}if(job==5){starting_xp11(s,XP_COOK,300);inv_add(s,BREAD);inv_add(s,CHEESE);}if(job==6){starting_xp11(s,XP_CRAFT,150);inv_add(s,SCREWDRIVER);inv_add(s,SAW);}if(job==7){starting_xp11(s,XP_AIM,300);starting_xp11(s,XP_RELOAD,150);}if(job==8){starting_xp11(s,XP_MELEE,300);starting_xp11(s,XP_CRAFT,75);}if(job==9)starting_xp11(s,XP_FIRST_AID,150);switch(job){case 10:starting_xp11(s,XP_FITNESS,150);starting_xp11(s,XP_MELEE,150);break;case 11:starting_xp11(s,XP_FARM,150);starting_xp11(s,XP_CRAFT,75);break;case 12:starting_xp11(s,XP_CRAFT,150);starting_xp11(s,XP_MELEE,75);break;case 13:starting_xp11(s,XP_FITNESS,150);starting_xp11(s,XP_MELEE,75);break;case 14:starting_xp11(s,XP_FITNESS,75);break;case 15:starting_xp11(s,XP_CRAFT,300);break;case 16:starting_xp11(s,XP_FARM,75);break;case 17:starting_xp11(s,XP_FITNESS,750);break;case 18:starting_xp11(s,XP_COOK,150);break;case 19:starting_xp11(s,XP_CRAFT,150);break;case 20:starting_xp11(s,XP_CRAFT,150);starting_xp11(s,XP_COOK,75);break;case 21:starting_xp11(s,XP_CRAFT,300);break;}if(trait==1)starting_xp11(s,XP_FITNESS,150);if(trait==5)starting_xp11(s,XP_FARM,150);if(trait==6)starting_xp11(s,XP_MELEE,150);}
static int job_points(int job){return job>=0&&job<JOB_COUNT?job1011_points[job]:0;}
static int trait_cost(int t){return t>0&&t<TRAIT_COUNT?trait1011_costs[t]:0;}
static int points_left(int job,unsigned traits){int pts=job_points(job);for(int t=1;t<TRAIT_COUNT;t++)if(traits&(1u<<t))pts-=trait_cost(t);return pts;}
static unsigned trait_toggle(unsigned mask,int t){if(t<1||t>=TRAIT_COUNT)return mask;unsigned bit=1u<<t;if(mask&bit)return mask&~bit;return trait1011_valid(mask|bit)?mask|bit:mask;}
static int creation_valid(int job,unsigned mask){return job>=0&&job<JOB_COUNT&&trait1011_valid(mask)&&points_left(job,mask)>=0;}
static void background24(Survival *s,int job,unsigned mask,int outfit){s->traits=0;apply_background(s,job,0);if(mask&2)s->xp[XP_FITNESS]+=150;if(mask&8)s->xp[XP_FITNESS]=0;if(mask&32)s->xp[XP_FARM]+=150;if(mask&64)s->xp[XP_MELEE]+=150;if(mask&(1u<<22))s->xp[XP_FIRST_AID]+=75;if(mask&(1u<<23))s->xp[XP_COOK]+=150;if(mask&(1u<<24))s->xp[XP_FARM]+=75;if(mask&(1u<<25))s->xp[XP_CRAFT]+=75;if(mask&(1u<<26))s->xp[XP_FITNESS]+=300;if(mask&(1u<<27))s->xp[XP_FITNESS]=0;if(mask&(1u<<28))s->xp[XP_MELEE]+=75;if(mask&(1u<<29))s->xp[XP_MELEE]=fmaxf(0,s->xp[XP_MELEE]-75);s->traits=mask;if(outfit&1){if(s->bag[JACKET]||inv_add(s,JACKET))s->jacket=1;}if(outfit&2){if(s->bag[PACK]||inv_add(s,PACK))s->pack=1;}}
static void g12_new(unsigned seed){loot26_reset();s28_reset();memset(destroyed111,0,sizeof destroyed111);stair109_reset();memset(u1010,0,sizeof u1010);memset(&compat16,0,sizeof compat16);memset(&legacy15,0,sizeof legacy15);memset(records,0,sizeof records);record_count=record_full=0;memset(&surv,0,sizeof surv);surv.hp=surv.hunger=surv.thirst=surv.stamina=surv.charge=100;surv.temperature=37;surv.rng=surv.world_seed=game_seed=seed?seed:73127;surv.loot_rarity=1;surv.difficulty=1;body_init(&surv.body);snprintf(surv.name,sizeof surv.name,"%s",create_name);inv_add(&surv,FOOD);inv_add(&surv,WATER);inv_add(&surv,CLOTH);background24(&surv,job_pick,trait_mask,create_outfit);surv.msg="Explore, loot, survive";game_loaded=1;sim_valid=0;}
/* Save only pointer-free state. The old survivor serializer validates inventory,
 * stats and injuries; the global sparse table has its own validation/checksum. */
#define G12_SAVE_ROOT "sdmc:/3ds/zomboid3ds-dev10-gameplay/"
static const char *g12_path(int backup){static char paths[2][160];snprintf(paths[backup],sizeof paths[backup],G12_SAVE_ROOT "survivor12-%d.sav%s",save_slot+1,backup?".bak":"");return paths[backup];}
static int g12_has_save(void){for(int i=0;i<2;i++){FILE *f=fopen(g12_path(i),"rb");if(f){fclose(f);return 1;}}return 0;}
typedef struct {uint32_t magic,version,world,seed,count;double x,y;int floor,zoom,dir;SaveData data;} G12Save;
static G12Save save12;static uint8_t blank_grid[CELLS];static SaveContext266 save_ctx;static G12Record load_records[G12_CAP];
typedef struct {uint32_t worn[WEAR12_SLOTS],gun_id;uint8_t learned[SKILL_COUNT];} Player12Extra;
static Player12Extra extra12_load;
static uint8_t appearance25_load;
static int appearance25_write(FILE *f,unsigned style){uint32_t v[2]={0x35325041u,style};uint32_t crc=crc32(0,(const unsigned char*)v,sizeof v);return style<=2&&fwrite(v,1,sizeof v,f)==sizeof v&&fwrite(&crc,1,4,f)==4;}
static int appearance25_read(FILE *f,int ver){appearance25_load=0;if(ver!=10&&ver!=11&&ver!=12&&ver!=13)return 1;uint32_t v[2],crc;if(fread(v,1,sizeof v,f)!=sizeof v||fread(&crc,1,4,f)!=4||v[0]!=0x35325041u||(ver==10&&v[1]<1)||v[1]>2||crc!=crc32(0,(const unsigned char*)v,sizeof v)||(ver==10&&(fgetc(f)!=EOF||ferror(f))))return 0;appearance25_load=v[1];return 1;}
static int extra12_active(const Survival *s){if(s->gun>1)return 1;for(int i=0;i<WEAR12_SLOTS;i++)if(s->worn12[i])return 1;for(int i=0;i<SKILL_COUNT;i++)if(s->learned12[i])return 1;for(int i=0;i<s->item_count;i++)if(food12_cooked(s->items[i].kind,s->items[i].age))return 1;for(int i=0;i<L15_LOOT;i++)if(legacy15.loot[i].used&&food12_cooked(legacy15.loot[i].item.kind,legacy15.loot[i].item.age))return 1;return 0;}
static int extra12_valid(const Player12Extra *e,const SaveData *d){if(d->gun>1){int found=0;for(int j=0;j<d->item_count&&j<INV_MAX;j++){const InventoryItem *v=d->items+j;if(v->id==e->gun_id&&e->gun_id&&v->kind==gun12_kind(d->gun)&&!v->in_pack)found=1;}if(!found)return 0;}else if(e->gun_id)return 0;for(int i=0;i<SKILL_COUNT;i++)if(e->learned[i]>5||(e->learned[i]&&i!=XP_FIRST_AID&&i!=XP_CRAFT&&i!=XP_COOK&&i!=XP_FARM))return 0;for(int slot=0;slot<WEAR12_SLOTS;slot++){if(!e->worn[slot])continue;int found=0;for(int j=0;j<d->item_count&&j<INV_MAX;j++){const InventoryItem *v=d->items+j;if(v->id!=e->worn[slot])continue;const Cat12Wear *m=cat12_wearable(v->kind);if(!m||m->slot!=slot||v->in_pack||v->age>=m->condition)return 0;found=1;}if(!found)return 0;}return 1;}
static int extra12_write(FILE *f,const Survival *s,const SaveData *d){Player12Extra e={0};e.gun_id=s->gun>1?s->gun12_id:0;memcpy(e.worn,s->worn12,sizeof e.worn);memcpy(e.learned,s->learned12,sizeof e.learned);uint32_t tag=0x58323150,crc=crc32(0,(const unsigned char*)&e,sizeof e);return extra12_valid(&e,d)&&fwrite(&tag,1,4,f)==4&&fwrite(&e,1,sizeof e,f)==sizeof e&&fwrite(&crc,1,4,f)==4;}
static int extra12_read(FILE *f,int ver,const SaveData *d){memset(&extra12_load,0,sizeof extra12_load);if(ver<8)return d->gun<=1;uint32_t tag,crc;return (ver==8||ver==10||ver==11||ver==12||ver==13)&&fread(&tag,1,4,f)==4&&tag==0x58323150&&fread(&extra12_load,1,sizeof extra12_load,f)==sizeof extra12_load&&fread(&crc,1,4,f)==4&&crc==crc32(0,(const unsigned char*)&extra12_load,sizeof extra12_load)&&extra12_valid(&extra12_load,d)&&(ver>=10||(fgetc(f)==EOF&&!ferror(f)));}
static int g12_save_valid(const G12Save *h){memset(&save_ctx,0,sizeof save_ctx);save_ctx.hash=hash_bytes(blank_grid,CELLS);return h->magic==0x47313253u&&((h->version>=1&&h->version<=8)||h->version==10||h->version==11||h->version==12||h->version==13)&&h->world==info.chunks&&h->seed&&h->count<=G12_CAP&&isfinite(h->x)&&isfinite(h->y)&&h->x>=0&&h->y>=0&&h->x<W10_MAX_COORD&&h->y<W10_MAX_COORD&&h->floor>=0&&h->floor<4&&h->zoom>=0&&h->zoom<ZOOM_COUNT&&h->dir>=0&&h->dir<8&&h->data.floor==0&&h->data.nz==0&&h->data.nl==0&&save_validate266(&h->data,&save_ctx)&&cat109_save_items(h->version,h->data.items,h->data.item_count);}
static uint32_t infection29_load;
static int sandbox29_write(FILE *f){uint32_t v[2]={0x39325350u,surv.infection29},crc=crc32(0,(const unsigned char*)v,sizeof v);return v[1]<=2&&fwrite(v,1,sizeof v,f)==sizeof v&&fwrite(&crc,1,4,f)==4;}
static int sandbox29_read(FILE *f,int version){infection29_load=0;if(version<13)return 1;uint32_t v[2],crc;if(fread(v,1,sizeof v,f)!=sizeof v||fread(&crc,1,4,f)!=4||v[0]!=0x39325350u||v[1]>2||crc!=crc32(0,(const unsigned char*)v,sizeof v)||fgetc(f)!=EOF||ferror(f))return 0;infection29_load=v[1];return 1;}
static int g12_checkpoint(const char *path,double px,double py,int dir){if(!game_loaded)return 0;if(stair109.active){px=stair109.ax;py=stair109.ay;}g12_commit();memset(&save12,0,sizeof save12);save12.magic=0x47313253;save12.version=CAT109_COUNT?((surv.infection29||surv.difficulty==3)?13:s28_active?12:loot26_active?11:surv.appearance25?10:extra12_active(&surv)?8:7):6;save12.world=info.chunks;save12.seed=game_seed;save12.count=record_count;save12.x=px;save12.y=py;save12.floor=surv.floor;save12.zoom=zoom_step;save12.dir=dir;int nz=surv.nz,nl=surv.nl,z=surv.floor,nb=surv.build_n,ng=surv.garden_n;surv.nz=surv.nl=surv.floor=surv.build_n=surv.garden_n=0;save_capture267(&save12.data,&surv,blank_grid,hash_bytes(blank_grid,CELLS),0,floor_grid,floor_live,24.5f,24.5f,1.f,0,dir,CHAR_SCALE_DEFAULT,32);surv.nz=nz;surv.nl=nl;surv.floor=z;surv.build_n=nb;surv.garden_n=ng;memset(save12.data.windows,0,sizeof save12.data.windows);memset(save12.data.curtains,0,sizeof save12.data.curtains);memset(save12.data.boards,0,sizeof save12.data.boards);save12.data.checksum=hash_bytes(&save12.data,offsetof(SaveData,checksum));if(!g12_save_valid(&save12))return 0;uint32_t crc=crc32(crc32(0,(const unsigned char*)&save12,sizeof save12),(const unsigned char*)records,sizeof records);char tmp[256],bak[256];snprintf(tmp,sizeof tmp,"%s.tmp",path);snprintf(bak,sizeof bak,"%s.bak",path);FILE *f=fopen(tmp,"wb");if(!f)return 0;int ok=fwrite(&save12,1,sizeof save12,f)==sizeof save12&&fwrite(records,1,sizeof records,f)==sizeof records&&fwrite(&crc,1,4,f)==4&&l15_write(f)&&c16_write(f)&&cat109_write(f,save12.version)&&u1010_write(f)&&(save12.version<8||extra12_write(f,&surv,&save12.data))&&(save12.version<10||appearance25_write(f,surv.appearance25))&&(save12.version<11||loot26_write(f))&&(save12.version<12||s28_write(f))&&(save12.version<13||sandbox29_write(f)); if(fclose(f))ok=0;if(!ok){remove(tmp);return 0;}f=fopen(path,"rb");if(f){fclose(f);remove(bak);if(rename(path,bak)){remove(tmp);return 0;}}if(rename(tmp,path)){rename(bak,path);return 0;}return 1;}
static int g12_load(const char *path,double *px,double *py,int *dir){FILE *f=fopen(path,"rb");if(!f)return 0;uint32_t crc=0;int ok=fread(&save12,1,sizeof save12,f)==sizeof save12&&fread(load_records,1,sizeof load_records,f)==sizeof load_records&&fread(&crc,1,4,f)==4&&l15_read(f,save12.version)&&c16_read(f,save12.version)&&cat109_read(f,save12.version)&&u1010_read(f,save12.version)&&extra12_read(f,save12.version,&save12.data)&&appearance25_read(f,save12.version)&&loot26_read(f,save12.version,load_records)&&s28_read(f,save12.version)&&sandbox29_read(f,save12.version);fclose(f);if(!ok||crc!=crc32(crc32(0,(const unsigned char*)&save12,sizeof save12),(const unsigned char*)load_records,sizeof load_records)||!g12_save_valid(&save12))return 0;unsigned n=0;for(unsigned i=0;i<G12_CAP;i++){G12Record *r=load_records+i;if(!r->used)continue;n++;if(r->used!=1||r->x<0||r->y<0||r->x>=W10_MAX_COORD/10||r->y>=W10_MAX_COORD/10||r->present>1||r->has_loot>1)return 0;if(r->present&&(!isfinite(r->enemy.x)||!isfinite(r->enemy.y)||fabsf(r->enemy.x)>128||fabsf(r->enemy.y)>128||!rangef(r->enemy.hp,0,2)||r->enemy.floor<0||r->enemy.floor>3))return 0;if(r->has_loot&&(r->loot.kind<0||r->loot.kind>=ITEMS||!item12_age_valid(r->loot.kind,r->loot.age)||r->loot.floor<0||r->loot.floor>3||r->loot.x<0||r->loot.x>=10||r->loot.y<0||r->loot.y>=10))return 0;}if(n!=save12.count)return 0;memcpy(records,load_records,sizeof records);legacy15=legacy15_load;compat16=compat16_load;memcpy(u1010,u1010_load,sizeof u1010);record_count=n;record_full=0;loot26_restore(save12.version);s28_restore(save12.version);floors_ready=0;save_restore(&save12.data,&surv,blank_grid);surv.infection29=infection29_load;surv.appearance25=appearance25_load;surv.gun12_id=extra12_load.gun_id;memcpy(surv.worn12,extra12_load.worn,sizeof surv.worn12);memcpy(surv.learned12,extra12_load.learned,sizeof surv.learned12);surv.floor=save12.floor;game_seed=save12.seed;*px=save12.x;*py=save12.y;*dir=save12.dir;zoom_step=save12.zoom;sim_valid=0;game_loaded=1;return 1;}
#endif
