#ifndef PZ_SAVE_H
#define PZ_SAVE_H
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
#include "survival.h"
/* Local versioned save. No pointers or navigation caches serialized. */
typedef struct {
 uint32_t magic,version,map_hash;
 float x,y,zoom,phase,hp,hunger,thirst,stamina,time,attack,bleeding,life_start,fatigue,xp[SKILL_COUNT],wetness,temperature,pain_relief;
 Body body;
 int floor,light,female,reanimated;float reanimate_delay;char name[25];float charge;unsigned hot[5];
 int facing,scale,deadzone,weapon,durability[2],jacket,pack,secondary,bag[ITEMS_V3],kills,life_kills,dead,won,nz,nl;
 unsigned rng,next_id,world_seed,traits;int loot_rarity; int item_count; InventoryItem items[INV_MAX];
 unsigned char grid[CELLS],windows[CELLS*2],curtains[CELLS*2],boards[CELLS*2],lamps[CELLS];int gun,rounds,occupation,trait;int build_n,garden_n,difficulty;Built built[BUILD_MAX];Garden garden[GARDEN_MAX];
 Enemy z[ZMAX];Loot l[LMAX];
 unsigned char explored[4][CELLS];
 unsigned char upper_open[3][CELLS];
 uint32_t checksum;
} SaveData;
static uint32_t hash_bytes(const void *v,size_t n){const unsigned char *p=v;uint32_t h=2166136261u;while(n--){h^=*p++;h*=16777619u;}return h;}
static uint32_t save_map_hash(const unsigned char *g){uint32_t h=hash_bytes(g,CELLS);if(floors_ready){h^=hash_bytes(floor_grid,sizeof floor_grid);h^=hash_bytes(stairs,stair_n*sizeof(StairLink));}return h;}
static int rangef(float v,float lo,float hi){return isfinite(v)&&v>=lo&&v<=hi;}
static int valid_pos(const unsigned char *g,float x,float y){return rangef(x,0,SIDE-.0001f)&&rangef(y,0,SIDE-.0001f)&&!(getflag(g,(int)x,(int)y)&BLOCK_SOLID);}
static void save_capture267(SaveData *d,const Survival *s,const unsigned char *g,uint32_t map_hash,int upper_ready,const unsigned char base[3][CELLS],const unsigned char live[3][CELLS],float x,float y,float zoom,float phase,int facing,int scale,int dz){
 memset(d,0,sizeof *d);d->magic=0x505A5341u;d->version=12;d->map_hash=map_hash;d->x=x;d->y=y;d->zoom=zoom;d->phase=phase;d->facing=facing;d->scale=scale;d->deadzone=dz;
 d->fatigue=s->fatigue;d->wetness=s->wetness;d->temperature=s->temperature;d->pain_relief=s->pain_relief;memcpy(d->xp,s->xp,sizeof d->xp);d->reanimated=s->reanimated;d->reanimate_delay=s->reanimate_delay;d->female=s->female;memcpy(d->name,s->name,sizeof d->name);d->floor=s->floor;d->light=s->light;d->charge=s->charge;memcpy(d->hot,s->hot,sizeof d->hot);d->hp=s->hp;d->hunger=s->hunger;d->thirst=s->thirst;d->stamina=s->stamina;d->time=s->time;d->attack=0;d->bleeding=s->bleeding;d->body=s->body;d->weapon=s->weapon;d->jacket=s->jacket;d->pack=s->pack;d->secondary=s->secondary;d->kills=s->kills;d->life_kills=s->life_kills;d->life_start=s->life_start;d->dead=s->dead;d->won=s->won;d->nz=s->nz;d->nl=s->nl;d->rng=s->rng;d->world_seed=s->world_seed;d->traits=s->traits;d->loot_rarity=s->loot_rarity;
 d->next_id=s->next_id;d->item_count=s->item_count;memcpy(d->items,s->items,sizeof d->items);memcpy(d->bag,s->bag,sizeof d->bag);memcpy(d->durability,s->durability,sizeof d->durability);memcpy(d->grid,g,CELLS);memcpy(d->windows,s->windows,sizeof d->windows);memcpy(d->curtains,s->curtains,sizeof d->curtains);memcpy(d->boards,s->boards,sizeof d->boards);memcpy(d->lamps,s->lamps,sizeof d->lamps);d->gun=s->gun;d->rounds=s->rounds;d->occupation=s->occupation;d->trait=s->trait;d->difficulty=s->difficulty;d->build_n=s->build_n;d->garden_n=s->garden_n;memcpy(d->built,s->built,sizeof d->built);memcpy(d->garden,s->garden,sizeof d->garden);memcpy(d->z,s->z,s->nz*sizeof(Enemy));memcpy(d->l,s->l,s->nl*sizeof(Loot));if(upper_ready)for(int f=0;f<3;f++)for(int i=0;i<CELLS;i++)d->upper_open[f][i]=base[f][i]^live[f][i];d->checksum=hash_bytes(d,offsetof(SaveData,checksum));
}
static void save_capture(SaveData *d,const Survival *s,const unsigned char *g,const unsigned char *orig,float x,float y,float zoom,float phase,int facing,int scale,int dz){save_capture267(d,s,g,save_map_hash(orig),floors_ready&&floor_live_ready,floor_grid,floor_live,x,y,zoom,phase,facing,scale,dz);}
/* Immutable validation context: a worker never consults the active map globals. */
typedef struct {unsigned char orig[CELLS],base[3][CELLS],live[3][CELLS];uint32_t hash;int ready;} SaveContext266;
static void save_context266(SaveContext266 *c,const unsigned char *orig){memcpy(c->orig,orig,CELLS);memcpy(c->base,floor_grid,sizeof c->base);memcpy(c->live,floor_live_ready?floor_live:floor_grid,sizeof c->live);c->hash=save_map_hash(orig);c->ready=floors_ready;}
static const unsigned char *save_level266(const SaveContext266 *c,const unsigned char *g,int floor){return floor==0?g:floor>=1&&floor<=3&&c->ready?c->live[floor-1]:NULL;}
static int save_validate266(const SaveData *d,const SaveContext266 *ctx){const unsigned char *orig=ctx->orig;
 if(d->magic!=0x505A5341u||d->version!=12||d->map_hash!=ctx->hash||d->checksum!=hash_bytes(d,offsetof(SaveData,checksum)))return 0;
 if(d->build_n<0||d->build_n>BUILD_MAX||d->garden_n<0||d->garden_n>GARDEN_MAX||d->difficulty<0||d->difficulty>3||d->loot_rarity<0||d->loot_rarity>2||!trait1011_valid(d->traits))return 0;
 for(int f=0;f<3;f++)for(int i=0;i<CELLS;i++){unsigned char v=d->upper_open[f][i];if(v&&(!ctx->ready||(v&~(ctx->base[f][i]&(DOOR_N|DOOR_W)))))return 0;}
 unsigned char added[CELLS];memset(added,0,sizeof added);
 for(int i=0;i<d->build_n;i++){Built b=d->built[i];if(b.cell<0||b.cell>=CELLS||b.kind<BUILT_WALL||b.kind>BUILT_FLOOR||b.orient>1||orig[b.cell]&BLOCK_SOLID)return 0;
  for(int j=0;j<i;j++)if(d->built[j].cell==b.cell&&((b.kind==BUILT_FLOOR&&d->built[j].kind==BUILT_FLOOR)||(b.kind!=BUILT_FLOOR&&d->built[j].kind!=BUILT_FLOOR&&d->built[j].orient==b.orient)))return 0;
  if(b.kind!=BUILT_FLOOR){int bit=b.orient?BLOCK_W:BLOCK_N;if((b.orient?b.cell%SIDE:b.cell/SIDE)==0||orig[b.cell]&(bit|(b.orient?DOOR_W:DOOR_N)))return 0;added[b.cell]|=bit;}}
 for(int i=0;i<CELLS;i++){unsigned char changed=d->grid[i]^orig[i];if(changed&~(DOOR_N|DOOR_W|added[i])||(d->grid[i]&~orig[i])!=added[i])return 0;}
 for(int i=0;i<d->garden_n;i++){Garden p=d->garden[i];if(p.cell<0||p.cell>=CELLS||orig[p.cell]&BLOCK_SOLID||!rangef(p.growth,0,1)||!rangef(p.water,0,100))return 0;for(int j=0;j<i;j++)if(d->garden[j].cell==p.cell)return 0;}
 for(int i=0;i<CELLS*2;i++)if(d->windows[i]>3||d->curtains[i]>1||d->boards[i]>4)return 0;for(int i=0;i<CELLS;i++)if(d->lamps[i]>1)return 0; if(d->gun<0||(d->gun>1&&!cat12_gun(gun12_kind(d->gun)))||d->rounds<0||d->rounds>gun12_capacity(d->gun)||((d->gun<=1&&(d->gun||d->rounds))&&!d->bag[PISTOL])||(d->gun&&d->weapon)||d->occupation<0||d->occupation>=JOB_COUNT||d->trait<0||d->trait>=TRAIT_COUNT)return 0;
 const unsigned char *pg=save_level266(ctx,d->grid,d->floor);if(!pg||!valid_pos(pg,d->x,d->y)||!rangef(d->zoom,.25f,1.f)||!rangef(d->phase,0,3600)||d->facing<0||d->facing>=8||d->scale<CHAR_SCALE_MIN||d->scale>CHAR_SCALE_MAX||(d->deadzone!=32&&d->deadzone!=48&&d->deadzone!=64))return 0;
 if(!rangef(d->hp,0,100)||!rangef(d->hunger,0,100)||!rangef(d->thirst,0,100)||!rangef(d->stamina,0,100)||!rangef(d->time,0,1e9f)||!rangef(d->attack,0,1)||!rangef(d->bleeding,0,PARTS*.45f)||d->nz<0||d->nz>ZMAX||d->nl<0||d->nl>LMAX||d->dead!=(d->hp==0)||d->won<0||d->won>1)return 0;
 if(!rangef(d->wetness,0,100)||!rangef(d->temperature,34,40)||!rangef(d->pain_relief,0,180)||!rangef(d->fatigue,0,100))return 0;for(int i=0;i<SKILL_COUNT;i++)if(!rangef(d->xp[i],0,10000))return 0;
 if(d->body.infected<0||d->body.infected>1||!rangef(d->body.infection_time,0,1e9f))return 0;
 for(int i=0;i<PARTS;i++){const BodyPart *p=&d->body.part[i];if(!rangef(p->fracture,0,2400)||p->splint<0||p->splint>1||(p->splint&&p->fracture<=0)||!rangef(p->contamination,0,100)||!rangef(p->health,0,100)||!rangef(p->scratch,0,10)||!rangef(p->cut,0,18)||!rangef(p->bite,0,65)||!rangef(p->bandage,0,PZ_BANDAGE_POWER+1)||p->wounds!=((p->scratch>0?SCRATCH:0)|(p->cut>0?CUT:0)|(p->bite>0?BITE:0)))return 0;}
 if(d->reanimated<0||d->reanimated>1||(d->reanimated&&(!d->dead||!d->body.infected))||!rangef(d->reanimate_delay,0,60))return 0;
 if(d->female<0||d->female>1||!memchr(d->name,0,sizeof d->name))return 0;
 if(d->light<0||d->light>1||!rangef(d->charge,0,100)||d->bag[TORCH]>1||(d->light&&(!d->bag[TORCH]||d->charge<=0)))return 0;
 if(d->jacket<0||(d->jacket>1&&!cat12_clothing(jacket_kind12(d->jacket)))||d->bag[JACKET]>1||(d->jacket==1&&!d->bag[JACKET]))return 0;
 const Cat111Melee *mw=cat111_melee(d->weapon);if(d->weapon!=0&&d->weapon!=BAT&&d->weapon!=AXE&&!mw)return 0;if(mw&&d->secondary)return 0;
 if(d->item_count<0||d->item_count>INV_MAX)return 0;
 int totals[ITEMS_V3]={0};float weight[2]={0};
 if(d->pack<0||(d->pack>1&&!cat112_pack(pack_kind112(d->pack)))||d->bag[PACK]>1||(d->pack==1&&!d->bag[PACK])||(d->secondary&&d->secondary!=BAT&&d->secondary!=AXE)||(d->secondary&&d->secondary==d->weapon))return 0;
 for(int i=0;i<d->item_count;i++){InventoryItem v=d->items[i];if(!item12_age_valid(v.kind,v.age)||v.kind<0||v.kind>=ITEMS||!v.id||v.id>d->next_id)return 0;for(int j=0;j<i;j++)if(d->items[j].id==v.id)return 0;if(v.in_pack<0||v.in_pack>1||(v.in_pack&&(!d->pack||v.kind==PACK||cat112_pack(v.kind)||(v.kind>=BAT&&v.kind<=AXE&&(v.kind==d->weapon||v.kind==d->secondary))||(v.kind==jacket_kind12(d->jacket)))))return 0;if(v.kind>=ITEMS_BUILTIN&&!cat109[v.kind-ITEMS_BUILTIN].usable)return 0;if(v.kind<ITEMS_V3)totals[v.kind]++;weight[v.in_pack]+=item_weight(v.kind);}
 if(d->gun>1&&d->rounds>0){const Cat12Mag *m=cat12_mag_for_gun(gun12_kind(d->gun));if(m){int found=0;for(int i=0;i<d->item_count;i++)if(d->items[i].kind==m->kind&&!d->items[i].in_pack){found=d->items[i].age==d->rounds;break;}if(!found)return 0;}}
 if(d->gun>1){int found=0;for(int i=0;i<d->item_count;i++)if(d->items[i].kind==gun12_kind(d->gun)&&!d->items[i].in_pack)found=1;if(!found)return 0;}
 if(weight[0]>INV_CAP+.001f||weight[1]>pack_capacity112(d->pack)+.001f)return 0;if(d->pack){int found=0;for(int i=0;i<d->item_count;i++)found|=d->items[i].kind==pack_kind112(d->pack)&&!d->items[i].in_pack;if(!found)return 0;}
 if(d->jacket){int found=0;for(int i=0;i<d->item_count;i++)found|=d->items[i].kind==jacket_kind12(d->jacket)&&!d->items[i].in_pack;if(!found)return 0;}
 for(int i=0;i<ITEMS_V3;i++)if(d->bag[i]!=totals[i])return 0;
 for(int i=0;i<2;i++)if(d->durability[i]<0||d->durability[i]>(i?PZ_AXE_COND:PZ_BAT_COND)||d->bag[BAT+i]!=(d->durability[i]>0))return 0;
 if(((d->weapon==BAT||d->weapon==AXE)&&!d->durability[d->weapon-BAT])||(d->secondary&&!d->durability[d->secondary-BAT]))return 0;if(mw){int found=0;for(int i=0;i<d->item_count;i++)if(d->items[i].kind==d->weapon&&!d->items[i].in_pack&&d->items[i].age<mw->condition)found=1;if(!found)return 0;}
 int kills=0;for(int i=0;i<d->nz;i++){const Enemy *e=&d->z[i];const unsigned char *eg=save_level266(ctx,d->grid,e->floor);if(!eg||e->crawler<0||e->crawler>1||e->former<0||e->former>1||e->look<0||e->look>7||!valid_pos(eg,e->x,e->y)||!valid_pos(eg,e->home_x,e->home_y)||!rangef(e->hp,0,2)||!rangef(e->down,0,4)||!rangef(e->attack,0,2)||!rangef(e->phase,0,1e9f)||e->dir<0||e->dir>=8||e->moving<0||e->moving>1)return 0;kills+=e->hp==0;}
 if(kills>d->kills||d->life_kills<0||d->life_kills>d->kills||!rangef(d->life_start,0,d->time))return 0;
 for(int i=0;i<d->nl;i++){const Loot *l=&d->l[i];if(!item12_age_valid(l->kind,l->age)||l->x<0||l->x>=SIDE||l->y<0||l->y>=SIDE||!save_level266(ctx,orig,l->floor)||(getflag(save_level266(ctx,orig,l->floor),l->x,l->y)&BLOCK_SOLID)||l->kind<0||l->kind>=ITEMS||l->used<0||l->used>1||l->container<0||l->container>7|| (l->container&&(l->fx<0||l->fx>=SIDE||l->fy<0||l->fy>=SIDE))||l->condition<0||l->condition>(l->kind==BAT?PZ_BAT_COND:l->kind==AXE?PZ_AXE_COND:0))return 0;}
 return 1;
}
static int save_validate(const SaveData *d,const unsigned char *orig){static SaveContext266 ctx;save_context266(&ctx,orig);return save_validate266(d,&ctx);}
static void save_set_explored(SaveData *d,const unsigned char explored[4][CELLS]){memcpy(d->explored,explored,sizeof d->explored);d->checksum=hash_bytes(d,offsetof(SaveData,checksum));}
static int save_read266(const char *path,SaveData *d,const SaveContext266 *ctx){FILE *f=fopen(path,"rb");if(!f)return 0;int ok=fread(d,1,sizeof *d,f)==sizeof *d&&fgetc(f)==EOF&&!ferror(f);fclose(f);return ok&&save_validate266(d,ctx);}
static int save_read(const char *path,SaveData *d,const unsigned char *orig){static SaveContext266 ctx;save_context266(&ctx,orig);return save_read266(path,d,&ctx);}
static int save_write266(const char *path,const SaveData *d,const SaveContext266 *ctx){
 char tmp[256],bak[256];if(snprintf(tmp,sizeof tmp,"%s.tmp",path)>=(int)sizeof tmp||snprintf(bak,sizeof bak,"%s.bak",path)>=(int)sizeof bak||!save_validate266(d,ctx))return 0;
 SaveData *check=malloc(sizeof *check);if(!check)return 0;
 int previous=save_read266(path,check,ctx);if(previous&&!memcmp(d,check,sizeof *d)){free(check);return 1;}
 FILE *f=fopen(tmp,"wb");if(!f){free(check);return 0;}int ok=fwrite(d,1,sizeof *d,f)==sizeof *d;if(fclose(f)!=0)ok=0;
 if(!ok||!save_read266(tmp,check,ctx)||memcmp(d,check,sizeof *d)){remove(tmp);free(check);return 0;}free(check);
 if(previous){remove(bak);if(rename(path,bak)!=0){remove(tmp);return 0;}}else remove(path);
 if(rename(tmp,path)!=0){remove(tmp);return 0;}return 1;
}
static int save_write(const char *path,const SaveData *d,const unsigned char *orig){static SaveContext266 ctx;save_context266(&ctx,orig);return save_write266(path,d,&ctx);}
static int save_load(const char *path,SaveData *d,const unsigned char *orig){if(save_read(path,d,orig))return 1;char bak[256];if(snprintf(bak,sizeof bak,"%s.bak",path)>=(int)sizeof bak)return 0;return save_read(bak,d,orig)?2:0;}
static void save_restore(const SaveData *d,Survival *s,unsigned char *g){
 floors_reset();if(floors_ready)for(int f=0;f<3;f++)for(int i=0;i<CELLS;i++)floor_live[f][i]^=d->upper_open[f][i];
 memset(s,0,sizeof *s);s->fatigue=d->fatigue;s->wetness=d->wetness;s->temperature=d->temperature;s->pain_relief=d->pain_relief;memcpy(s->xp,d->xp,sizeof s->xp);s->reanimated=d->reanimated;s->reanimate_delay=d->reanimate_delay;s->female=d->female;memcpy(s->name,d->name,sizeof s->name);s->floor=d->floor;s->light=d->light;s->charge=d->charge;memcpy(s->hot,d->hot,sizeof s->hot);s->hp=d->hp;s->hunger=d->hunger;s->thirst=d->thirst;s->stamina=d->stamina;s->time=d->time;s->attack=0;s->bleeding=d->bleeding;s->body=d->body;s->weapon=d->weapon;s->jacket=d->jacket;s->pack=d->pack;s->secondary=d->secondary;s->kills=d->kills;s->life_kills=d->life_kills;s->life_start=d->life_start;s->dead=d->dead;s->won=d->won;s->nz=d->nz;s->nl=d->nl;s->rng=d->rng;s->world_seed=d->world_seed;s->traits=d->traits;s->loot_rarity=d->loot_rarity;
 s->next_id=d->next_id;s->item_count=d->item_count;memcpy(s->items,d->items,sizeof s->items);memset(s->bag,0,sizeof s->bag);for(int i=0;i<s->item_count;i++)s->bag[s->items[i].kind]++;memcpy(s->durability,d->durability,sizeof s->durability);memcpy(g,d->grid,CELLS);memcpy(s->windows,d->windows,sizeof s->windows);memcpy(s->curtains,d->curtains,sizeof d->curtains);memcpy(s->boards,d->boards,sizeof d->boards);memcpy(s->lamps,d->lamps,sizeof d->lamps);s->gun=d->gun;s->rounds=d->rounds;s->occupation=d->occupation;s->trait=d->trait;s->difficulty=d->difficulty;s->build_n=d->build_n;s->garden_n=d->garden_n;memcpy(s->built,d->built,sizeof s->built);memcpy(s->garden,d->garden,sizeof s->garden);memcpy(s->z,d->z,sizeof s->z);memcpy(s->l,d->l,sizeof s->l);nav_build(s->dist,level_grid(g,s->floor),(int)d->x,(int)d->y);s->msg="Save loaded";
}
#endif
