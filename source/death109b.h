#ifndef PZ_DEATH109B_H
#define PZ_DEATH109B_H
#include <errno.h>
#include <sys/stat.h>
/* Archive only the three exact slot files. No world/asset paths are touched.
 * Use a fresh suffix and undo completed moves if a later rename fails. */
static int death109b_exists(const char *p){struct stat st;if(!stat(p,&st))return S_ISREG(st.st_mode)?1:-1;return errno==ENOENT?0:-1;}
static int archive_slot109b(const char *base){
 char from[3][256],to[3][256];int exists[3],moved[3]={0},any=0;
 const char *suffix[]={"",".bak",".tmp"};
 for(int i=0;i<3;i++){if(snprintf(from[i],sizeof from[i],"%s%s",base,suffix[i])>=(int)sizeof from[i])return 0;exists[i]=death109b_exists(from[i]);if(exists[i]<0)return 0;any|=exists[i];}if(!any)return 0;
 int free_id=0;for(int n=1;n<=999;n++){int used=0;for(int i=0;i<3;i++){if(snprintf(to[i],sizeof to[i],"%s.deleted-%03d",from[i],n)>=(int)sizeof to[i])return 0;int e=death109b_exists(to[i]);if(e<0)return 0;used|=e;}if(!used){free_id=n;break;}}if(!free_id)return 0;
 for(int i=0;i<3;i++)if(exists[i]){if(rename(from[i],to[i])){int ok=1;for(int j=i-1;j>=0;j--)if(moved[j]&&rename(to[j],from[j]))ok=0;return ok?0:-1;}moved[i]=1;}return 1;
}
static int death109b_hit(int x,int y){if(x<35||x>=285)return -1;for(int i=0;i<3;i++)if(y>=50+i*51&&y<90+i*51)return i;return -1;}
static int delete109b_hit(int x,int y){if(y<148||y>=188)return -1;return x>=20&&x<150?0:x>=170&&x<300?1:-1;}
/* Original respawn_position score, bounded to currently loaded ground tiles.
 * Keep the world seed, sparse records, clock, loot, construction and doors. */
static int respawn109b(double *px,double *py){
 if(!surv.dead||!sim_valid)return 0;
 int best=-1;float score=-1e9f;for(int i=0;i<CELLS;i++){int a=i%SIDE,b=i/SIDE,meta=0,f=g12_tile(ox+a,oy+b,0,&meta);if(f<0||(f&BLOCK_SOLID)||!(meta&1)||((meta>>2)&7))continue;W10Chunk *c=w10_find(chunks,W10_CHUNKS,(ox+a)/10,(oy+b)/10);if(!c||!spawn112_tile(c,ox+a,oy+b))continue;float dist=gap2(a+.5f,b+.5f,*px-ox,*py-oy);if(dist<16)continue;float d=10000;for(int j=0;j<surv.nz;j++)if(surv.z[j].hp>0&&surv.z[j].floor==0)d=fminf(d,gap2(a+.5f,b+.5f,surv.z[j].x,surv.z[j].y));if(d<16)continue;float v=fminf(d,100.f)-.05f*dist;if(v>score){best=i;score=v;}}
 if(best<0){surv.msg="No safe indoor spawn nearby";return 0;}
 /* Ground loot is globally keyed: never append an untracked local actor/item.
  * Reserve all slots before mutation, so a full overlay cannot destroy gear. */
 int need=surv.item_count+surv.rounds,free_count=0;for(int i=0;i<L15_LOOT;i++)free_count+=!legacy15.loot[i].used;
 if(free_count<need){surv.msg="Not enough ground item space";return 0;}
 int x=(int)*px,y=(int)*py,z=surv.floor;if(stair109.active){x=(int)stair109.ax;y=(int)stair109.ay;}
 if(g12_tile(x,y,z,NULL)<0){surv.msg="Waiting for death location";return 0;}
 g12_commit();int slot=0;for(int i=0;i<need;i++){while(legacy15.loot[slot].used)slot++;int k=i<surv.item_count?surv.items[i].kind:gun12_ammo(surv.gun);legacy15.loot[slot++]=(L15Loot){1,{.x=x,.y=y,.fx=x,.fy=y,.container=7,.floor=z,.kind=k,.condition=k==BAT||k==AXE?surv.durability[k-BAT]:0,.age=i<surv.item_count?surv.items[i].age:0}};}
 /* Same character reset as original respawn.h, but preserve global records.
  * Existing save format has no separate former-survivor actor/corpse record. */
 surv.dead=0;surv.gun12_id=0;surv.gun=surv.rounds=surv.occupation=surv.trait=0;surv.shot_noise=0;surv.reanimated=0;surv.reanimate_delay=0;surv.traits=0;surv.light=0;surv.charge=100;memset(surv.hot,0,sizeof surv.hot);surv.pack=0;surv.item_count=0;memset(surv.bag,0,sizeof surv.bag);memset(surv.items,0,sizeof surv.items);surv.floor=0;surv.hp=surv.hunger=surv.thirst=surv.stamina=100;surv.fatigue=surv.wetness=surv.pain_relief=0;surv.temperature=37;memset(surv.xp,0,sizeof surv.xp);memset(surv.learned12,0,sizeof surv.learned12);memset(surv.worn12,0,sizeof surv.worn12);surv.bleeding=surv.attack=surv.nav_timer=0;surv.strike_kind=surv.hit_event=0;surv.stumble=surv.impact_left=0;memset(surv.windup,0,sizeof surv.windup);memset(surv.stagger,0,sizeof surv.stagger);surv.weapon=surv.secondary=surv.jacket=0;memset(surv.durability,0,sizeof surv.durability);body_init(&surv.body);surv.life_start=surv.time;surv.life_kills=surv.kills;inv_add(&surv,FOOD);inv_add(&surv,WATER);inv_add(&surv,CLOTH);background24(&surv,job_pick,trait_mask,create_outfit);surv.msg="New survivor in existing world";stair109_reset();*px=ox+best%SIDE+.5;*py=oy+best/SIDE+.5;sim_valid=0;surv.nz=surv.nl=0;return 1;
}
#endif
