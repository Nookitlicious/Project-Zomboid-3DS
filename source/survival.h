#ifndef PZ_SURVIVAL_H
#define PZ_SURVIVAL_H
#include <math.h>
#include <string.h>
#include <stdint.h>
#include <stdlib.h>
#include "movement.h"
#include "character.h"
#include "body.h"
#include "floors.h"
#include "clock12.h"
#define ZMAX 32
#define Z_INITIAL 6
#define LMAX 384
#define INV_MAX 64
#define BUILD_MAX 96
#define GARDEN_MAX 24
#define SKILL_COUNT 8
#define WEAR12_SLOTS 7
#include "background1011.h"
typedef struct {short cell;unsigned char kind,orient;} Built;
typedef struct {short cell;float growth,water;} Garden;
enum {BUILT_WALL=1,BUILT_FENCE,BUILT_FLOOR};
#define INV_CAP 15.f
#define CELLS (SIDE*SIDE)
enum {FOOD,WATER,MED,BAT,AXE,CLOTH,JACKET,PACK,TORCH,BATTERY,CHOC,ORANGE,EMPTY_BOTTLE,RAW_EGG,COOKED_EGG,PAINKILLERS,DISINFECTANT,PISTOL,AMMO,PLANK,NAILS,HAMMER,SEEDS,TROWEL,CABBAGE,SAW,SCREWDRIVER,BREAD,CHEESE,SANDWICH,TUNA,TUNA_OPEN,OPENER,POTATO,CARROT,SHEET,SPLINT,TWINE,
 CRISPS,CRACKERS,CEREAL,PEANUT_BUTTER,BEEF_JERKY,RAISINS,GRANOLA_BAR,COOKIES,CANDY,GUMMY_BEARS,TORTILLA_CHIPS,SUNFLOWER_SEEDS,ITEMS_BUILTIN};
#include "catalog109.h"
#include "catalog11.h"
#include "catalog111.h"
#include "catalog112.h"
#include "catalog12.h"
#include "catalog27.h"
#define ITEMS (ITEMS_BUILTIN+CAT109_COUNT)
#include "catalog28.h"
#define ITEMS_V3 38
_Static_assert(CRISPS==ITEMS_V3,"Legacy item IDs changed");
static const char *item_name(int k){static const char *n[]={"Apple","Water","Bandage","Baseball bat","Fire axe","Cloth scrap","Leather jacket","School bag","Flashlight","Battery","Chocolate","Orange","Empty bottle","Raw egg","Cooked egg","Painkillers","Disinfectant","9mm pistol","9mm round","Plank","Nails","Hammer","Cabbage seeds","Garden trowel","Cabbage","Saw","Screwdriver","Bread","Cheese","Cheese sandwich","Canned tuna","Opened tuna","Can opener","Potato","Carrots","Sheet","Splint","Twine","Chips","Crackers","Cereal","Peanut butter","Beef jerky","Raisins","Granola bar","Cookies","Candy","Gummy bears","Tortilla chips","Sunflower seeds"};return k>=0&&k<ITEMS_BUILTIN?n[k]:k>=ITEMS_BUILTIN&&k<ITEMS?cat109[k-ITEMS_BUILTIN].name:"Unknown";}
static const char *weapon_name(int k){return k==BAT?"Bat":k==AXE?"Axe":cat111_melee(k)?item_name(k):"Fists";}
typedef struct {float x,y,home_x,home_y,hp,attack,phase;int dir,moving;float down;int floor,former,look,crawler;} Enemy;
typedef struct {int x,y,kind,used,container,fx,fy,condition;float age;int floor;} Loot;
typedef struct {int kind; unsigned id;int in_pack;float age;} InventoryItem;
static int cat109_save_items(int version,const InventoryItem *items,int count){if(count<0||count>INV_MAX)return 0;if(version<5||version==6)for(int i=0;i<count;i++)if(items[i].kind>=ITEMS_BUILTIN)return 0;return 1;}
typedef struct {float hp,hunger,thirst,stamina,attack,nav_timer;double time;float ai_clock;float bleeding,life_start;float fatigue,xp[SKILL_COUNT];float wetness,temperature,pain_relief;Body body;int weapon,durability[2],jacket,pack,secondary;int bag[ITEMS]; InventoryItem items[INV_MAX]; unsigned next_id; int item_count; int kills,life_kills,dead,won,nz,nl,floor;unsigned hot[5];int light;int female,reanimated;float reanimate_delay;char name[25];float charge;unsigned rng,world_seed,traits;int loot_rarity;Enemy z[ZMAX];Loot l[LMAX];unsigned char windows[CELLS*2],curtains[CELLS*2],boards[CELLS*2],lamps[CELLS];int gun,rounds,occupation,trait;int build_n,garden_n;Built built[BUILD_MAX];Garden garden[GARDEN_MAX];int difficulty;float shot_noise;short dist[CELLS];const char *msg; /* Runtime combat only: saves retain the existing world format. */
 float windup[ZMAX],stagger[ZMAX],impact_left,stumble;int strike_kind,strike_dir,strike_weapon,strike_floor,hit_event,attack_anim;float attack_anim_total;uint32_t worn12[WEAR12_SLOTS],gun12_id;uint8_t learned12[SKILL_COUNT];uint8_t appearance25,infection29; float alert29[ZMAX],lastx29[ZMAX],lasty29[ZMAX];uint8_t sensed29[ZMAX];} Survival;
enum {XP_FITNESS,XP_MELEE,XP_FIRST_AID,XP_CRAFT,XP_COOK,XP_FARM,XP_AIM,XP_RELOAD};
static int has_trait(const Survival *s,int t){return t>0&&t<TRAIT_COUNT&&(s->trait==t||!!(s->traits&(1u<<t)));}
static float job_xp11(int job,int skill){switch(job){case 1:case 6:case 12:case 15:case 19:case 20:case 21:return skill==XP_CRAFT?1.25f:1.f;case 2:case 7:return skill==XP_AIM||skill==XP_RELOAD?1.25f:1.f;case 3:case 11:case 16:return skill==XP_FARM?1.25f:1.f;case 4:case 9:return skill==XP_FIRST_AID?1.25f:1.f;case 5:case 18:return skill==XP_COOK?1.25f:1.f;case 8:return skill==XP_MELEE?1.25f:1.f;case 10:case 13:case 14:case 17:return skill==XP_FITNESS?1.25f:1.f;default:return 1.f;}}
static const int skill_threshold12[]={0,75,150,300,750,1500,3000,4500,6000,7500,9000};
static int skill_level(float xp){int l=0;while(l<10&&xp>=skill_threshold12[l+1])l++;return l;}
static void skill_gain(Survival *s,int skill,float amount){if(skill<0||skill>=SKILL_COUNT||amount<=0)return;float gain=amount*job_xp11(s->occupation,skill)*(has_trait(s,2)?1.3f:has_trait(s,4)?.75f:1.f);unsigned tier=s->learned12[skill];static const float mult[]={1,3,5,8,12,16};if(tier>=1&&tier<=5&&s->xp[skill]>=skill_threshold12[2*tier-2]&&s->xp[skill]<skill_threshold12[2*tier]){float room=skill_threshold12[2*tier]-s->xp[skill],boost=fminf(gain*mult[tier],room);gain=boost+fmaxf(0,gain-boost/mult[tier]);}s->xp[skill]=fminf(10000.f,s->xp[skill]+gain);}
static void fatigue_tick(Survival *s,float dt,int moving,int running,int rest,int sleep){if(s->dead)return;float rate=sleep?(sleep==2?-1.35f:-.65f):rest?.25f:running&&moving?.95f:moving?.60f:.48f;s->fatigue=fminf(100.f,fmaxf(0.f,s->fatigue+dt*rate*(rate>0?(has_trait(s,12)?.75f:has_trait(s,13)?1.30f:1.f):1.f)));}
static float fatigue_speed(const Survival *s){return (1.f-fmaxf(0.f,s->fatigue-40.f)*.005f)*(has_trait(s,3)?.90f:has_trait(s,1)?1.05f:has_trait(s,26)?1.10f:has_trait(s,27)?.95f:1.f);}
static float item_weight(int k){static const float w[]={PZ_APPLE_WEIGHT,PZ_WATER_WEIGHT,PZ_BANDAGE_WEIGHT,PZ_BAT_WEIGHT,PZ_AXE_WEIGHT,PZ_CLOTH_WEIGHT,PZ_JACKET_WEIGHT,PZ_PACK_WEIGHT,PZ_TORCH_WEIGHT,PZ_BATTERY_WEIGHT,PZ_CHOC_WEIGHT,PZ_ORANGE_WEIGHT,PZ_EMPTY_WEIGHT,PZ_EGG_WEIGHT,PZ_EGG_WEIGHT,PZ_PILLS_WEIGHT,PZ_DISINF_WEIGHT,PZ_PISTOL_WEIGHT,PZ_AMMO_WEIGHT,PZ_PLANK_WEIGHT,PZ_NAILS_WEIGHT,PZ_HAMMER_WEIGHT,PZ_SEEDS_WEIGHT,PZ_TROWEL_WEIGHT,PZ_CABBAGE_WEIGHT,PZ_SAW_WEIGHT,PZ_SCREWDRIVER_WEIGHT,PZ_BREAD_WEIGHT,PZ_CHEESE_WEIGHT,PZ_SANDWICH_WEIGHT,PZ_TUNA_WEIGHT,PZ_TUNA_OPEN_WEIGHT,PZ_OPENER_WEIGHT,PZ_POTATO_WEIGHT,PZ_CARROT_WEIGHT,PZ_SHEET_WEIGHT,PZ_SPLINT_WEIGHT,PZ_TWINE_WEIGHT,0.2f,0.2f,0.3f,0.3f,0.1f,0.1f,0.1f,0.2f,0.1f,0.1f,0.2f,0.1f};if(k>=ITEMS_BUILTIN&&k<ITEMS)return cat109[k-ITEMS_BUILTIN].weight;return k>=0&&k<ITEMS_BUILTIN?w[k]:0;}
static float storage_weight(const Survival *s,int pack){float w=0;for(int i=0;i<s->item_count;i++)if(s->items[i].in_pack==pack)w+=item_weight(s->items[i].kind);return w;}
/* Keep 0/1 legacy pack values. Imported back slot encodes item kind+1. */
static int pack_kind112(int pack){return pack==1?PACK:pack>ITEMS_BUILTIN?pack-1:-1;}
static int pack_value112(int k){return k==PACK?1:cat112_pack(k)?k+1:0;}
static float pack_capacity112(int pack){const Cat112Pack *p=cat112_pack(pack_kind112(pack));return pack==1?PZ_PACK_CAP:p?p->capacity:0;}
static float inv_weight(const Survival *s){const Cat112Pack *p=cat112_pack(pack_kind112(s->pack));float reduction=p?p->reduction:PZ_PACK_REDUCTION;return storage_weight(s,0)+storage_weight(s,1)*(1.f-reduction/100.f);}
static float storage_cap112(const Survival *s,int pack){return pack?pack_capacity112(s->pack):INV_CAP;}
static float storage_cap(int pack){return pack?PZ_PACK_CAP:INV_CAP;}
static int has_tool11(const Survival *s,int k){if(k<0||k>=ITEMS)return 0;if(s->bag[k])return 1;int i=k==HAMMER?0:k==SAW?1:k==SCREWDRIVER?2:k==TROWEL?3:k==OPENER?4:-1;if(i<0||!cat11_ready())return 0;int v=cat11_tools[i];return v>=ITEMS_BUILTIN&&v<ITEMS&&s->bag[v]>0;}
static int inv_count(const Survival *s,int pack){int n=0;for(int i=0;i<s->item_count;i++)n+=s->items[i].in_pack==pack;return n;}
static int inv_at(const Survival *s,int pack,int row){for(int i=0;i<s->item_count;i++)if(s->items[i].in_pack==pack&&row--==0)return i;return -1;}
static int inv_find(const Survival *s,unsigned id){for(int i=0;i<s->item_count;i++)if(s->items[i].id==id)return i;return -1;}
static unsigned inv_first(const Survival *s,int kind){for(int i=0;i<s->item_count;i++)if(s->items[i].kind==kind)return s->items[i].id;return 0;}
/* Existing gun/rounds fields retain 0/1 for legacy pistol; new imported
 * internal-magazine guns use kind+1. Unload before switching weapon types. */
static int gun12_kind(int g){return g>ITEMS_BUILTIN?g-1:PISTOL;}
static int gun12_value(int k){return k==PISTOL?1:cat12_gun(k)?k+1:0;}
static int gun12_ammo(int g){const Cat12Gun *m=cat12_gun(gun12_kind(g));return m?m->ammo:AMMO;}
static int gun12_capacity(int g){const Cat12Gun *m=cat12_gun(gun12_kind(g));return m?m->capacity:PZ_PISTOL_CLIP;}
static int gun12_index(const Survival *s){int k=gun12_kind(s->gun);const Cat12Gun *m=cat12_gun(k);if(m){int i=inv_find(s,s->gun12_id);return i>=0&&s->items[i].kind==k&&!s->items[i].in_pack&&s->items[i].age<m->condition?i:-1;}for(int i=0;i<s->item_count;i++)if(s->items[i].kind==k&&!s->items[i].in_pack)return i;return -1;}
static int gun12_switchable(const Survival *s,int g){return s->gun==g||!s->rounds||((s->gun<=1)&&(g<=1));}
/* Detachable magazines retain their loaded rounds in the existing item age field.
 * The first compatible magazine in main inventory is the inserted magazine
 * while rounds>0. Lock matching magazine movement until it is ejected. */
static int gun27_mag_index(const Survival *s){const Cat12Mag *m=cat12_mag_for_gun(gun12_kind(s->gun));if(!m)return -1;for(int i=0;i<s->item_count;i++)if(s->items[i].kind==m->kind&&!s->items[i].in_pack)return i;return -1;}
static int gun27_mag_locked(const Survival *s,int kind){const Cat12Mag *m=cat12_mag_for_gun(gun12_kind(s->gun));return s->rounds>0&&m&&kind==m->kind;}
static int gun12_active_item(const Survival *s,unsigned id,int k){return s->gun>1?s->gun12_id==id&&k==gun12_kind(s->gun):k==PISTOL&&(s->gun||s->rounds);}
static int gun12_equip(Survival *s,unsigned id,int toggle){int i=inv_find(s,id);if(i<0||s->items[i].in_pack||s->dead)return 0;int k=s->items[i].kind,g=gun12_value(k);const Cat12Gun *m=cat12_gun(k);if(!g)return 0;int same=s->gun==g&&(!m||s->gun12_id==id);int target=toggle&&same?0:g;if((target&&m&&s->items[i].age>=m->condition)||!gun12_switchable(s,target)||(m&&s->rounds&&!same)){s->msg="Unload firearm before switching, or check condition";return 0;}s->gun=target;s->gun12_id=target&&m?id:0;if(target)s->weapon=0;s->msg=target?"Firearm equipped":"Firearm holstered";return 1;}
static int wear12_is(const Survival *s,unsigned id){if(!id)return 0;for(int i=0;i<WEAR12_SLOTS;i++)if(s->worn12[i]==id)return 1;return 0;}
static void wear12_remove(Survival *s,unsigned id){if(id)for(int i=0;i<WEAR12_SLOTS;i++)if(s->worn12[i]==id)s->worn12[i]=0;}
static int wear12_equip(Survival *s,unsigned id,int toggle){int i=inv_find(s,id);if(i<0||s->dead||s->items[i].in_pack)return 0;const Cat12Wear *m=cat12_wearable(s->items[i].kind);if(!m||m->slot>=WEAR12_SLOTS||s->items[i].age>=m->condition)return 0;s->worn12[m->slot]=(toggle&&s->worn12[m->slot]==id)?0:id;s->msg=s->worn12[m->slot]?"Clothing equipped":"Clothing removed";return 1;}
static const Cat12Wear *wear12_at(const Survival *s,int slot,int *idx){*idx=inv_find(s,s->worn12[slot]);if(*idx<0)return NULL;const InventoryItem *v=s->items+*idx;const Cat12Wear *m=cat12_wearable(v->kind);return m&&m->slot==slot&&!v->in_pack&&v->age<m->condition?m:NULL;}
static int wear12_covers(int slot,int part){switch(slot){case 0:case 5:return part>=FOREARM_L&&part<=TORSO_LOWER;case 6:return part==UPPERARM_L||part==UPPERARM_R||part==TORSO_UPPER||part==TORSO_LOWER;case 1:return part>=GROIN&&part<=LOWERLEG_R;case 2:return part==FOOT_L||part==FOOT_R;case 3:return part==HEAD;case 4:return part==HAND_L||part==HAND_R;default:return 0;}}
static int wear12_blocks(Survival *s,int part,unsigned kind,unsigned roll){for(int slot=0;slot<WEAR12_SLOTS;slot++){int idx;const Cat12Wear *m=wear12_at(s,slot,&idx);if(!m||!wear12_covers(slot,part))continue;int block=(roll+slot*37u)%100<(kind==BITE?m->bite:m->scratch);s->items[idx].age=fminf(m->condition,s->items[idx].age+1);if(s->items[idx].age>=m->condition)s->worn12[slot]=0;if(block)return 1;}return 0;}
static float wear12_insulation(const Survival *s){float n=0;for(int slot=0;slot<WEAR12_SLOTS;slot++){int idx;const Cat12Wear *m=wear12_at(s,slot,&idx);if(m)n+=m->insulation*.12f;}return fminf(.65f,n);}
static float wear12_rain(const Survival *s){float n=0;for(int slot=0;slot<WEAR12_SLOTS;slot++){int idx;const Cat12Wear *m=wear12_at(s,slot,&idx);if(m)n+=m->water*.08f;}return 1.f-fminf(.45f,n);}
static int book12_can(const Survival *s,const Cat12Book *b){if(!b||s->dead||b->skill>=SKILL_COUNT||b->tier<1||b->tier>5)return 0;int l=skill_level(s->xp[b->skill]);return l>=2*b->tier-2&&l<2*b->tier&&s->learned12[b->skill]!=b->tier;}
static int book12_finish(Survival *s,unsigned id){int i=inv_find(s,id);const Cat12Book *b=i>=0?cat12_book(s->items[i].kind):NULL;if(!book12_can(s,b)){s->msg="Book not useful at current skill level";return 0;}s->learned12[b->skill]=b->tier;s->msg="Book read: skill XP multiplier active";return 1;}
/* Keep the legacy 0/1 jacket encoding; imported items use kind+1. */
static int jacket_kind12(int j){return j==1?JACKET:j>ITEMS_BUILTIN?j-1:-1;}
static int jacket_value12(int k){return k==JACKET?1:cat12_clothing(k)?k+1:0;}
static int jacket_index12(const Survival *s){int k=jacket_kind12(s->jacket);for(int i=0;i<s->item_count;i++)if(s->items[i].kind==k&&!s->items[i].in_pack)return i;return -1;}
static int jacket_equip12(Survival *s,unsigned id,int toggle){int i=inv_find(s,id);if(i<0||s->items[i].in_pack)return 0;int v=jacket_value12(s->items[i].kind);if(!v)return 0;s->jacket=toggle&&s->jacket==v?0:v;s->msg=s->jacket?"Clothing equipped":"Clothing removed";return 1;}
static float jacket_insulation12(const Survival *s){if(s->jacket==1)return .18f;const Cat12Clothing *m=cat12_clothing(jacket_kind12(s->jacket));int i=jacket_index12(s);return m&&i>=0&&s->items[i].age<m->condition?m->insulation*.30f:0;}
static float jacket_rain12(const Survival *s){if(s->jacket==1)return .28f;const Cat12Clothing *m=cat12_clothing(jacket_kind12(s->jacket));int i=jacket_index12(s);return m&&i>=0&&s->items[i].age<m->condition?.65f*(1.f-.85f*m->water):.65f;}
static int jacket_blocks12(Survival *s,int part,unsigned kind,unsigned roll){if(s->jacket==1)return body_jacket_blocks(part,kind,roll);int i=jacket_index12(s);const Cat12Clothing *m=cat12_clothing(jacket_kind12(s->jacket));if(!m||i<0||s->items[i].age>=m->condition||!(part==FOREARM_L||part==FOREARM_R||part==UPPERARM_L||part==UPPERARM_R||part==TORSO_UPPER||part==TORSO_LOWER))return 0;int block=roll%100<(kind==BITE?m->bite:m->scratch);s->items[i].age=fminf(m->condition,s->items[i].age+1);return block;}
static int melee_index111(const Survival *s,int k){const Cat111Melee *m=cat111_melee(k);if(!m)return -1;for(int i=0;i<s->item_count;i++)if(s->items[i].kind==k&&!s->items[i].in_pack&&s->items[i].age<m->condition)return i;return -1;}
static int melee_equip111(Survival *s,unsigned id){int i=inv_find(s,id);if(i<0)return 0;const Cat111Melee *m=cat111_melee(s->items[i].kind);if(!m||s->items[i].in_pack||s->items[i].age>=m->condition||!gun12_switchable(s,0))return 0;int first=melee_index111(s,m->kind);if(first<0)return 0;InventoryItem v=s->items[first];s->items[first]=s->items[i];s->items[i]=v;s->weapon=m->kind;s->secondary=0;s->gun=0;s->gun12_id=0;s->msg="Weapon equipped";return 1;}
static int inv_add_to(Survival *s,int k,int pack){if(k<0||k>=ITEMS||(k>=ITEMS_BUILTIN&&!cat109[k-ITEMS_BUILTIN].usable)||s->item_count>=INV_MAX||(pack&&(!s->pack||k==PACK||cat112_pack(k)))||storage_weight(s,pack)+item_weight(k)>storage_cap112(s,pack)+.001f||((k==BAT||k==AXE||k==JACKET||k==PACK||k==TORCH||k==PISTOL)&&s->bag[k]))return 0;s->items[s->item_count++]=(InventoryItem){k,++s->next_id,pack};s->bag[k]++;return 1;}
static int inv_add(Survival *s,int k){return inv_add_to(s,k,0);}
static int inv_transfer(Survival *s,unsigned id,int pack){int i=inv_find(s,id);if(i<0||!s->pack)return 0;InventoryItem *v=&s->items[i];int k=v->kind;if(v->in_pack==pack||gun27_mag_locked(s,k)||wear12_is(s,id)||gun12_active_item(s,id,k)||k==PACK||cat112_pack(k)||(k==s->weapon&&((k>=BAT&&k<=AXE)||cat111_melee(k)))||(k==s->secondary&&k>=BAT&&k<=AXE)||(k==jacket_kind12(s->jacket))||storage_weight(s,pack)+item_weight(k)>storage_cap112(s,pack)+.001f)return 0;v->in_pack=pack;return 1;}
static int equip_pack112(Survival *s,unsigned id,int toggle){int i=inv_find(s,id);if(i<0||s->items[i].in_pack)return 0;int value=pack_value112(s->items[i].kind);if(!value)return 0;if(s->pack==value&&!toggle)return 1;if(s->pack&&inv_count(s,1)){s->msg="Empty backpack first";return 0;}s->pack=s->pack==value?0:value;s->msg=s->pack?"Backpack equipped":"Backpack removed";return 1;}
static int equip_pack(Survival *s){if(s->pack)return equip_pack112(s,inv_first(s,pack_kind112(s->pack)),1);return equip_pack112(s,inv_first(s,PACK),1);}
static int equip_hand(Survival *s,int k,int second){if((second&&cat111_melee(s->weapon))||(!second&&!gun12_switchable(s,0)))return 0;int i=inv_find(s,inv_first(s,k));if((k!=BAT&&k!=AXE)||i<0||s->items[i].in_pack)return 0;int *slot=second?&s->secondary:&s->weapon,*other=second?&s->weapon:&s->secondary;if(!second){s->gun=0;s->gun12_id=0;}if(*slot==k)*slot=0;else {*slot=k;if(*other==k)*other=0;}return 1;}
static int inv_remove(Survival *s,unsigned id){int i=inv_find(s,id);if(i<0)return 0;int k=s->items[i].kind;if(gun27_mag_locked(s,k))return 0;if(k==pack_kind112(s->pack)&&inv_count(s,1))return 0;if(s->gun>1&&gun12_active_item(s,id,k)&&s->rounds)return 0;wear12_remove(s,id);if(gun12_active_item(s,id,k)){s->gun=0;s->rounds=0;s->gun12_id=0;}if(k==pack_kind112(s->pack))s->pack=0;if(k==jacket_kind12(s->jacket))s->jacket=0;if(k==TORCH)s->light=0;if((k>=BAT&&k<=AXE)||cat111_melee(k)){if(s->weapon==k)s->weapon=0;if(s->secondary==k)s->secondary=0;}s->bag[k]--;memmove(s->items+i,s->items+i+1,(s->item_count-i-1)*sizeof *s->items);s->item_count--;return 1;}
static int inv_convert(Survival *s,unsigned id,int kind){int i=inv_find(s,id);if(i<0||kind<0||kind>=ITEMS)return 0;InventoryItem *v=&s->items[i];if(gun27_mag_locked(s,v->kind)||gun27_mag_locked(s,kind)||wear12_is(s,id)||gun12_active_item(s,id,v->kind)||v->kind==pack_kind112(s->pack)||v->kind==jacket_kind12(s->jacket)||(v->in_pack&&(kind==PACK||cat112_pack(kind))))return 0;if(storage_weight(s,v->in_pack)-item_weight(v->kind)+item_weight(kind)>storage_cap112(s,v->in_pack)+.001f)return 0;s->bag[v->kind]--;s->bag[kind]++;v->kind=kind;return 1;}
static void inv_remove_kind(Survival *s,int k){inv_remove(s,inv_first(s,k));}
/* Match exact original materials without renumbering inventory or consuming tools. */
static int material27_count(const Survival *s,int role){int n=0;for(int i=0;i<s->item_count;i++)n+=cat27_role(role,s->items[i].kind);return n;}
static unsigned material27_first(const Survival *s,int role){for(int i=0;i<s->item_count;i++)if(cat27_role(role,s->items[i].kind))return s->items[i].id;return 0;}
static int material27_remove(Survival *s,int role){return inv_remove(s,material27_first(s,role));}
static int mag27_fill(Survival *s,unsigned id,int limit){int i=inv_find(s,id);if(i<0)return 0;const Cat12Mag *m=cat12_magazine(s->items[i].kind);if(!m)return 0;int n=0;limit=limit<m->capacity?limit:m->capacity;while((i=inv_find(s,id))>=0&&s->items[i].age<limit&&s->bag[m->ammo]&&inv_remove(s,inv_first(s,m->ammo))){i=inv_find(s,id);s->items[i].age+=1;n++;}return n;}
static int mag27_service(Survival *s,unsigned id){int i=inv_find(s,id);if(i<0)return 0;const Cat12Mag *m=cat12_magazine(s->items[i].kind);if(!m||gun27_mag_locked(s,m->kind)){s->msg="Eject magazine first";return 0;}if(s->items[i].age<m->capacity&&s->bag[m->ammo]){int n=mag27_fill(s,id,m->capacity);s->msg=n?"Magazine filled":"Cannot fill magazine";return n;}int n=0;while((i=inv_find(s,id))>=0&&s->items[i].age>=1&&inv_add(s,m->ammo)){i=inv_find(s,id);s->items[i].age-=1;n++;}s->msg=n?"Rounds removed from magazine":"No ammunition or inventory space";return n;}
static int gun27_can_load(const Survival *s){if(!s->gun||gun12_index(s)<0||s->rounds>=gun12_capacity(s->gun))return 0;const Cat12Mag *m=cat12_mag_for_gun(gun12_kind(s->gun));if(!m)return s->bag[gun12_ammo(s->gun)]>0;int i=gun27_mag_index(s);return i>=0&&((!s->rounds&&s->items[i].age>0)||s->bag[m->ammo]>0);}
static int gun12_load(Survival *s){if(!s->gun||gun12_index(s)<0||s->dead)return 0;const Cat12Mag *m=cat12_mag_for_gun(gun12_kind(s->gun));if(m){int i=gun27_mag_index(s);if(i<0){s->msg="Find matching magazine in main inventory";return 0;}unsigned id=s->items[i].id;int cap=gun12_capacity(s->gun);if(s->items[i].age>cap){s->msg="Magazine contains too many rounds for firearm";return 0;}int old=s->rounds;mag27_fill(s,id,cap);i=inv_find(s,id);s->rounds=(int)s->items[i].age;int n=s->rounds-old;if(n>0)skill_gain(s,XP_RELOAD,1);s->msg=s->rounds?"Magazine inserted / loaded":"Magazine empty";return n;}int ammo=gun12_ammo(s->gun),cap=gun12_capacity(s->gun),n=0;while(s->rounds<cap&&s->bag[ammo]&&inv_remove(s,inv_first(s,ammo))){s->rounds++;n++;}if(n)skill_gain(s,XP_RELOAD,1);s->msg=n?"Firearm loaded":"No matching ammunition";return n;}
static int gun12_unload(Survival *s){if(cat12_mag_for_gun(gun12_kind(s->gun))){int n=s->rounds;s->rounds=0;s->msg="Magazine ejected; rounds retained";return n;}int ammo=gun12_ammo(s->gun),n=0;while(s->rounds&&inv_add(s,ammo)){s->rounds--;n++;}s->msg=s->rounds?"Inventory full":"Firearm unloaded";return n;}
static int gun27_fire_round(Survival *s){if(s->rounds<=0)return 0;if(cat12_mag_for_gun(gun12_kind(s->gun))){int i=gun27_mag_index(s);if(i<0||s->items[i].age!=s->rounds){s->msg="Magazine state invalid; unload firearm";return 0;}s->items[i].age-=1;}s->rounds--;return 1;}


static const int sx4[]={1,-1,0,0},sy4[]={0,0,1,-1};
static unsigned randstep(Survival *s){s->rng=s->rng*1664525u+1013904223u;return s->rng;}
static float gap2(float a,float b,float x,float y){float dx=a-x,dy=b-y;return dx*dx+dy*dy;}
static int edge_ok(const unsigned char *g,int x,int y,int nx,int ny){return !(getflag(g,x,y)&BLOCK_SOLID)&&step_ok(g,x+.5f,y+.5f,nx+.5f,ny+.5f);}
static void nav_build267(short *d,const unsigned char *g,int x,int y,int *q){int head=0,tail=0;for(int i=0;i<CELLS;i++)d[i]=-1;if(getflag(g,x,y)&BLOCK_SOLID)return;int a=y*SIDE+x;q[tail++]=a;d[a]=0;while(head<tail){a=q[head++];x=a%SIDE;y=a/SIDE;for(int k=0;k<4;k++){int nx=x+sx4[k],ny=y+sy4[k];if(!edge_ok(g,x,y,nx,ny))continue;int b=ny*SIDE+nx;if(d[b]>=0)continue;d[b]=d[a]+1;q[tail++]=b;}}}
static void nav_build(short *d,const unsigned char *g,int x,int y){static int q[CELLS];nav_build267(d,g,x,y,q);}
/* Direct contact ray: never slide around an obstacle or accept an endpoint
 * on the wrong side of a wall just because it is close. Exact corners require
 * both routes clear. Collision (not visual transparency) governs contact. */
static int reach(const unsigned char *g,float x,float y,float tx,float ty){
 if(!g||local_cell(x,y)<0||local_cell(tx,ty)<0)return 0;
 int a=(int)x,b=(int)y,c=(int)tx,d=(int)ty;
 if((getflag(g,a,b)|getflag(g,c,d))&BLOCK_SOLID)return 0;
 float dx=tx-x,dy=ty-y,ax=fabsf(dx),ay=fabsf(dy);
 int sx=dx>0?1:-1,sy=dy>0?1:-1;
 float ix=ax>0?1.f/ax:INFINITY,iy=ay>0?1.f/ay:INFINITY;
 float nx=ax>0?(sx>0?a+1-x:x-a)*ix:INFINITY,ny=ay>0?(sy>0?b+1-y:y-b)*iy:INFINITY;
 for(int i=0;i<2*SIDE&&(a!=c||b!=d);i++){
  if(a==c)nx=INFINITY;if(b==d)ny=INFINITY;
  if(fabsf(nx-ny)<1e-6f){if(!edge_ok(g,a,b,a+sx,b)||!edge_ok(g,a,b,a,b+sy)||!edge_ok(g,a+sx,b,a+sx,b+sy)||!edge_ok(g,a,b+sy,a+sx,b+sy))return 0;a+=sx;b+=sy;nx+=ix;ny+=iy;}
  else if(nx<ny){if(!edge_ok(g,a,b,a+sx,b))return 0;a+=sx;nx+=ix;}
  else {if(!edge_ok(g,a,b,a,b+sy))return 0;b+=sy;ny+=iy;}
 }
 return a==c&&b==d;
}
static void surv_init267(Survival *s,const unsigned char *g,float x,float y,int difficulty,unsigned seed,int *scratch){memset(s,0,sizeof *s);s->hp=s->hunger=s->thirst=s->stamina=s->charge=100;s->temperature=37.f;body_init(&s->body);s->difficulty=difficulty;s->world_seed=s->rng=seed?seed:73127;s->loot_rarity=1;strcpy(s->name,"Survivor");inv_add(s,FOOD);inv_add(s,WATER);inv_add(s,CLOTH);s->msg="Explore, loot, survive";nav_build267(s->dist,g,(int)x,(int)y,scratch);
 for(int kind=0;kind<2;kind++){int goal=kind?18:difficulty==3?0:difficulty==0?3:difficulty==2?12:Z_INITIAL;for(int j=0;j<goal;j++){int best=-1;unsigned score=0;for(int i=0;i<CELLS;i++){int d=s->dist[i];if(d<(kind?2:6))continue;float xx=i%SIDE+.5f,yy=i/SIDE+.5f;int ok=1;for(int k=0;k<s->nz;k++)if(gap2(xx,yy,s->z[k].x,s->z[k].y)<(kind?1.1f:9.f))ok=0;for(int k=0;k<s->nl;k++)if(gap2(xx,yy,s->l[k].x+.5f,s->l[k].y+.5f)<4.f)ok=0;if(!ok)continue;unsigned r=randstep(s);if(best<0||r>score){best=i;score=r;}}if(best<0)break;if(kind){s->l[s->nl++]=(Loot){best%SIDE,best/SIDE,j==0?BAT:j==1?AXE:j%4==3?CLOTH:(j-2)%3,0};}else{float xx=best%SIDE+.5f,yy=best/SIDE+.5f;s->z[s->nz++]=(Enemy){.x=xx,.y=yy,.home_x=xx,.home_y=yy,.hp=2,.dir=4};}}}}
static void surv_init_seed(Survival *s,const unsigned char *g,float x,float y,int difficulty,unsigned seed){static int scratch[CELLS];surv_init267(s,g,x,y,difficulty,seed,scratch);}
static void surv_init_mode(Survival *s,const unsigned char *g,float x,float y,int difficulty){surv_init_seed(s,g,x,y,difficulty,73127);}
static void surv_init(Survival *s,const unsigned char *g,float x,float y){surv_init_mode(s,g,x,y,1);}
static int surv_collect_to(Survival *s,Loot *l,int pack){if(s->dead||l->used||l->floor!=s->floor)return 0;if(!inv_add_to(s,l->kind,pack)){s->msg="Inventory full or item already owned";return 0;}s->items[s->item_count-1].age=l->age;l->used=1;if(l->kind==BAT||l->kind==AXE){int w=l->kind-BAT;s->durability[w]=l->condition>0?l->condition:l->kind==BAT?PZ_BAT_COND:PZ_AXE_COND;}s->msg=item_name(l->kind);return 1;}
static int surv_collect(Survival *s,Loot *l){return surv_collect_to(s,l,0);}
static int loot_reachable(const unsigned char *g,float x,float y,const Loot *l){if(!g)return 0;if(l->container&&l->container!=7){int a=(int)x,b=(int)y,fx=l->fx,fy=l->fy;if(abs(a-fx)+abs(b-fy)!=1||getflag(g,a,b)&BLOCK_SOLID)return 0;if(a!=fx&&(getflag(g,a>fx?a:fx,b)&(BLOCK_W|DOOR_W)))return 0;if(b!=fy&&(getflag(g,a,b>fy?b:fy)&(BLOCK_N|DOOR_N)))return 0;return 1;}float tx=(l->container==7?l->fx:l->x)+.5f,ty=(l->container==7?l->fy:l->y)+.5f;return gap2(x,y,tx,ty)<1.3f*1.3f&&reach(g,x,y,tx,ty);}
static int surv_loot(Survival *s,const unsigned char *g,float x,float y){int best=-1;float d=1.3f*1.3f;for(int i=0;i<s->nl;i++){Loot *l=&s->l[i];float a=l->x+.5f,b=l->y+.5f,q=gap2(x,y,a,b);if(l->floor==s->floor&&!l->used&&q<d&&loot_reachable(level_grid(g,s->floor),x,y,l)){best=i;d=q;}}if(best<0)return 0;return surv_collect(s,&s->l[best]);}
static void surv_bandage(Survival *s,int part){if(s->dead)return;if(!s->bag[MED]){s->msg="No bandages";return;}if(!body_bandage(&s->body,part)){s->msg="Select an uncovered wound";return;}inv_remove_kind(s,MED);s->bleeding=body_bleed(&s->body);s->msg="Bandage applied";}
static int is_food(int k){return cat111_inplace(k)!=NULL|| (k>=ITEMS_V3&&k<ITEMS_BUILTIN)||(k>=ITEMS_BUILTIN&&k<ITEMS&&(cat109[k-ITEMS_BUILTIN].edible||cat11_food(k-ITEMS_BUILTIN)))||k==FOOD||k==CHOC||k==ORANGE||k==RAW_EGG||k==COOKED_EGG||k==CABBAGE||k==BREAD||k==CHEESE||k==SANDWICH||k==TUNA_OPEN||k==POTATO||k==CARROT;}
static void surv_light(Survival *s){if(!s->bag[TORCH]){s->msg="Find a flashlight first";return;}if(s->charge<=0){s->msg="Replace flashlight battery";return;}s->light=!s->light;s->msg=s->light?"Flashlight on":"Flashlight off";}
static void surv_battery(Survival *s,unsigned id){if(!s->bag[TORCH]||s->charge>=99){s->msg="Flashlight not ready for a new battery";return;}if(inv_remove(s,id)){s->charge=100;s->msg="Battery replaced";}}
static float food_rotten(int k){const Cat111Inplace *p=cat111_inplace(k);if(p)return p->rotten;const Cat111Cook *c=cat111_cook(k);if(c)return c->rotten;const Cat11Food *v=cat11_food(k-ITEMS_BUILTIN);if(v)return v->rotten;return k==FOOD?PZ_APPLE_ROTTEN:k==ORANGE?PZ_ORANGE_ROTTEN:k==RAW_EGG||k==COOKED_EGG?PZ_EGG_ROTTEN:k==CABBAGE?PZ_CABBAGE_ROTTEN:k==BREAD?PZ_BREAD_ROTTEN:k==CHEESE?PZ_CHEESE_ROTTEN:k==SANDWICH?PZ_SANDWICH_ROTTEN:k==TUNA_OPEN?PZ_TUNA_OPEN_ROTTEN:k==POTATO?PZ_POTATO_ROTTEN:k==CARROT?PZ_CARROT_ROTTEN:0;}
static float food_fresh(int k){const Cat111Inplace *p=cat111_inplace(k);if(p)return p->fresh;const Cat111Cook *c=cat111_cook(k);if(c)return c->fresh;const Cat11Food *v=cat11_food(k-ITEMS_BUILTIN);if(v)return v->fresh;return k==FOOD?PZ_APPLE_FRESH:k==ORANGE?PZ_ORANGE_FRESH:k==RAW_EGG||k==COOKED_EGG?PZ_EGG_FRESH:k==CABBAGE?PZ_CABBAGE_FRESH:k==BREAD?PZ_BREAD_FRESH:k==CHEESE?PZ_CHEESE_FRESH:k==SANDWICH?PZ_SANDWICH_FRESH:k==TUNA_OPEN?PZ_TUNA_OPEN_FRESH:k==POTATO?PZ_POTATO_FRESH:k==CARROT?PZ_CARROT_FRESH:0;}
/* Preserve elapsed food age in the existing field and mark in-place cooked
 * foods with a disjoint range. Only these exact food IDs accept that range. */
#define FOOD12_COOKED_FLAG (-1.f)
static int food12_cooked(int k,float age){return age<=FOOD12_COOKED_FLAG&&cat111_inplace(k)!=NULL;}
static float food12_age(int k,float age){return food12_cooked(k,age)?FOOD12_COOKED_FLAG-age:age;}
static int item12_age_valid(int k,float age){const Cat12Mag *m=cat12_magazine(k);if(m)return isfinite(age)&&age>=0&&age<=m->capacity&&age==floorf(age);return isfinite(age)&&((age>=0&&age<=10000.f)||(food12_cooked(k,age)&&age>=FOOD12_COOKED_FLAG-10000.f));}
static float food12_advance(int k,float age,float days){float next=fminf(10000.f,food12_age(k,age)+days);return food12_cooked(k,age)?FOOD12_COOKED_FLAG-next:next;}
static const char *food_state(int k,float age){const Cat12Mag *m=cat12_magazine(k);if(m){static char b[32];snprintf(b,sizeof b," (%d/%d)",(int)age,m->capacity);return b;}float r=food_rotten(k),a=food12_age(k,age);return r>0&&a>=r?" (Rotten)":food12_cooked(k,age)?(r>0&&a>=food_fresh(k)?" (Cooked, stale)":" (Cooked)"):r>0&&a>=food_fresh(k)?" (Stale)":cat111_inplace(k)?" (Uncooked)":"";}
static int (*food28_power)(const Survival *,const Loot *);
static void food_age_tick(Survival *s,float dt){float days=dt/240.f;for(int i=0;i<s->item_count;i++)if(food_rotten(s->items[i].kind)>0)s->items[i].age=food12_advance(s->items[i].kind,s->items[i].age,days);for(int i=0;i<s->nl;i++)if(!s->l[i].used&&food_rotten(s->l[i].kind)>0)s->l[i].age=food12_advance(s->l[i].kind,s->l[i].age,days*(s->l[i].container==1&&(food28_power?food28_power(s,&s->l[i]):s->time<3360)?.2f:1.f));}
static void surv_use(Survival *s,int item){if(s->dead||item<0||item>=ITEMS)return;if(item==MED){surv_bandage(s,body_worst(&s->body));return;}if(!s->bag[item]){s->msg="No supplies of that type";return;}if(item>=ITEMS_BUILTIN){const Cat111Inplace *p=cat111_inplace(item);if(p){unsigned id=inv_first(s,item);int i=inv_find(s,id);if(i<0)return;float age=s->items[i].age;if(!food12_cooked(item,age)){s->msg="Cook food before eating";return;}if(p->rotten>0&&food12_age(item,age)>=p->rotten){s->msg="Rotten food - unsafe to eat";return;}if((p->hunger<=0||s->hunger>=99)&&(p->thirst<=0||s->thirst>=99)){s->msg="Already full";return;}if(inv_remove(s,id)){s->hunger=fmaxf(0,fminf(100,s->hunger+p->hunger));s->thirst=fmaxf(0,fminf(100,s->thirst+p->thirst));s->msg="Cooked food eaten";}return;}const Cat109Item *v=&cat109[item-ITEMS_BUILTIN];const Cat11Food *m=cat11_food(item-ITEMS_BUILTIN);if(!m&&!v->edible){s->msg="Item-specific action not supported yet";return;}unsigned id=inv_first(s,item);int i=inv_find(s,id);if(i<0)return;float age=s->items[i].age;if(m&&m->rotten>0&&age>=m->rotten){s->msg="Rotten food - unsafe to eat";return;}float h=m?m->hunger:v->hunger,t=m?m->thirst:v->thirst;if((h<=0||s->hunger>=99)&&(t<=0||s->thirst>=99)){s->msg="Already full";return;}if(!inv_remove(s,id))return;s->hunger=fmaxf(0,fminf(100,s->hunger+h));s->thirst=fmaxf(0,fminf(100,s->thirst+t));s->msg=m&&m->rotten>0&&age>=m->fresh?"Stale food eaten":"Food eaten";return;}if(item>=ITEMS_V3&&item<ITEMS_BUILTIN){static const float gain[]={15.f,12.f,25.f,30.f,12.f,10.f,15.f,20.f,10.f,10.f,15.f,10.f};if(s->hunger>=99){s->msg="Already full";return;}s->hunger=fminf(100,s->hunger+gain[item-ITEMS_V3]);inv_remove_kind(s,item);s->msg="Food eaten";return;}if(is_food(item)){int fi=inv_find(s,inv_first(s,item));if(fi>=0&&food_rotten(item)>0&&s->items[fi].age>=food_rotten(item)){s->msg="Rotten food - unsafe to eat";return;}if(s->hunger>=99&&s->thirst>=99){s->msg="Already full";return;}float hunger=item==FOOD?PZ_APPLE_HUNGER:item==CHOC?PZ_CHOC_HUNGER:item==ORANGE?PZ_ORANGE_HUNGER:item==CABBAGE?PZ_CABBAGE_HUNGER:item==BREAD?PZ_BREAD_HUNGER:item==CHEESE?PZ_CHEESE_HUNGER:item==SANDWICH?PZ_SANDWICH_HUNGER:item==TUNA_OPEN?PZ_TUNA_OPEN_HUNGER:item==POTATO?PZ_POTATO_HUNGER:item==CARROT?PZ_CARROT_HUNGER:PZ_EGG_HUNGER,thirst=item==FOOD?PZ_APPLE_THIRST:item==CHOC?PZ_CHOC_THIRST:item==ORANGE?PZ_ORANGE_THIRST:item==CABBAGE?PZ_CABBAGE_THIRST:item==BREAD?PZ_BREAD_THIRST:item==CHEESE?PZ_CHEESE_THIRST:item==SANDWICH?PZ_SANDWICH_THIRST:item==TUNA_OPEN?PZ_TUNA_OPEN_THIRST:item==POTATO?PZ_POTATO_THIRST:item==CARROT?PZ_CARROT_THIRST:PZ_EGG_THIRST;s->hunger=fminf(100,s->hunger-hunger);s->thirst=fminf(100,s->thirst-thirst);}else if(item==WATER){if(s->thirst>=99){s->msg="Already full";return;}if(!inv_convert(s,inv_first(s,WATER),EMPTY_BOTTLE)){s->msg="Cannot empty bottle";return;}s->thirst=fminf(100,s->thirst+45);s->msg="Drank water; empty bottle kept";return;}else return;if(item==RAW_EGG){s->hp=fmaxf(1,s->hp-5.f);s->msg="Raw egg: stomach upset";}else {int fi=inv_find(s,inv_first(s,item));s->msg=fi>=0&&food_rotten(item)>0&&s->items[fi].age>=food_fresh(item)?"Stale food eaten":"Food eaten";}inv_remove_kind(s,item);}
static void surv_cycle(Survival *s){if(s->dead)return;int options[]={0,BAT,AXE};int k=s->weapon==BAT?1:s->weapon==AXE?2:0;for(int i=1;i<=3;i++){int w=options[(k+i)%3];int idx=w?inv_find(s,inv_first(s,w)):-1;if(!w||(idx>=0&&s->durability[w-BAT]>0&&!s->items[idx].in_pack)){if(w==s->secondary)s->secondary=0;s->weapon=w;s->msg=weapon_name(w);return;}}}
static int area_cleared26(const Survival *s){for(int i=0;i<s->nz;i++)if(s->z[i].hp>0)return 0;return 1;}
static void melee_hit111(Survival *s,const unsigned char *g,float x,float y,int dir,const Cat111Melee *m){
 int i=melee_index111(s,m->kind);if(i<0){s->weapon=0;s->msg="Weapon unavailable";return;}if(s->stamina<m->cost){s->msg="Too tired to attack";return;}
 s->stamina-=m->cost;s->attack=m->swing;int best=-1;float dist=m->range*m->range;
 for(int j=0;j<s->nz;j++){Enemy *e=s->z+j;float q=gap2(x,y,e->x,e->y);if(e->floor!=s->floor||e->hp<=0||q>=dist||!reach(g,x,y,e->x,e->y))continue;int d=(char_direction((e->x-x)-(e->y-y),(e->x-x)+(e->y-y))-dir+8)%8;if(q>.25f&&d>1&&d<7)continue;best=j;dist=q;}
 if(best<0){s->msg="Swing missed";return;}Enemy *e=s->z+best;skill_gain(s,XP_MELEE,1);float strength=has_trait(s,6)?1.15f:has_trait(s,7)?.8f:has_trait(s,28)?1.075f:has_trait(s,29)?.9f:1;
 float damage=(m->lo+(m->hi-m->lo)*(randstep(s)%1001)/1000.f)*fmaxf(.5f,fminf(1.f,.55f+s->stamina*.009f))*fmaxf(.65f,1.f-s->fatigue*.0035f)*(1+.035f*skill_level(s->xp[XP_MELEE]))*strength;
 e->hp=fmaxf(0,e->hp-damage);e->attack=.65f;s->windup[best]=0;s->stagger[best]=.25f;if(e->hp<=0){s->kills++;s->won=area_cleared26(s);s->msg="Zombie killed";}else if(randstep(s)%100<35){e->down=4;e->moving=0;s->msg="Zombie knocked down";}else s->msg="Zombie hit";
 if(randstep(s)%m->chance==0){s->items[i].age+=1;if(s->items[i].age>=m->condition){unsigned id=s->items[i].id;inv_remove(s,id);s->weapon=0;s->msg="Weapon broke";}}
}
static void surv_hit(Survival *s,const unsigned char *g,float x,float y,int dir){if(s->dead||s->attack>0)return;g=level_grid(g,s->floor);if(!g)return;int weapon=s->weapon;const Cat111Melee *m=cat111_melee(weapon);if(m){melee_hit111(s,g,x,y,dir,m);return;}float cost=weapon==AXE?16:weapon==BAT?12:10;float radius=weapon==AXE?PZ_AXE_RANGE:weapon==BAT?PZ_BAT_RANGE:1.1f;if(s->stamina<cost){s->msg="Too tired to attack";return;}s->attack=weapon==AXE?.72f:weapon==BAT?.54f:.42f;s->stamina-=cost;int best=-1;float dist=radius*radius;for(int i=0;i<s->nz;i++){Enemy *z=&s->z[i];float q=gap2(x,y,z->x,z->y);if(z->floor!=s->floor||z->hp<=0||q>=dist||!reach(g,x,y,z->x,z->y))continue;float dx=z->x-x,dy=z->y-y;int d=char_direction(dx-dy,dx+dy);int delta=(d-dir+8)%8;if(q>.25f&&delta>1&&delta<7)continue;best=i;dist=q;}if(best<0){s->msg="Swing missed";return;}Enemy *z=&s->z[best];skill_gain(s,XP_MELEE,1.f);float lo=weapon==AXE?PZ_AXE_MIN:weapon==BAT?PZ_BAT_MIN:.5f,hi=weapon==AXE?PZ_AXE_MAX:weapon==BAT?PZ_BAT_MAX:.5f;z->hp-=(lo+(hi-lo)*(randstep(s)%1001)/1000.f)*fmaxf(.5f,fminf(1.f,.55f+s->stamina*.009f))*fmaxf(.65f,1.f-s->fatigue*.0035f)*(1.f+.035f*skill_level(s->xp[XP_MELEE]))*(has_trait(s,6)?1.15f:has_trait(s,7)?.80f:has_trait(s,28)?1.075f:has_trait(s,29)?.90f:1.f);z->attack=.65f;s->windup[best]=0;s->stagger[best]=.25f;int broken=0;if(weapon>=BAT&&randstep(s)%(weapon==BAT?PZ_BAT_CHANCE:PZ_AXE_CHANCE)==0&&--s->durability[weapon-BAT]<=0){s->durability[weapon-BAT]=0;inv_remove_kind(s,weapon);s->weapon=0;broken=1;}if(z->hp<=0){z->hp=0;s->kills++;s->msg="Zombie down";if(area_cleared26(s)){s->won=1;s->msg="Area cleared! Keep surviving";}}else {if(weapon&&randstep(s)%100<(weapon==AXE?60:35)){z->down=4.f;z->moving=0;s->msg="Zombie knocked down";}else s->msg="Zombie hit";}if(broken)s->msg="Weapon broke; using fists";}
/* A separate defensive shove, with collision-safe knockback and recovery. */
static int combat_target(const Survival *s,const unsigned char *g,float x,float y,int prone,float radius){
 if(!g)return -1;int best=-1;float dist=radius*radius;for(int i=0;i<s->nz;i++){const Enemy *e=&s->z[i];float q=gap2(x,y,e->x,e->y);if(e->floor!=s->floor||e->hp<=0||(e->down>0)!=prone||q>dist||!reach(g,x,y,e->x,e->y))continue;best=i;dist=q;}return best;
}
static int aim_facing(const Survival *s,const unsigned char *g,float x,float y,int facing,float dx,float dy,int manual){
 if(manual)return manual-1;g=level_grid(g,s->floor);float best=16.f;int chosen=-1;if(g)for(int i=0;i<s->nz;i++){const Enemy *e=&s->z[i];float d=gap2(x,y,e->x,e->y);if(e->floor==s->floor&&e->hp>0&&e->down<=0&&d<best&&reach(g,x,y,e->x,e->y)){best=d;chosen=i;}}
 if(chosen>=0){const Enemy *e=&s->z[chosen];return char_direction((e->x-x)-(e->y-y),(e->x-x)+(e->y-y));}return fabsf(dx)+fabsf(dy)>.1f?char_direction(dx,dy):facing;
}
static int combat_target_direction(const Survival *s,const unsigned char *g,float x,float y,int prone,float radius,int dir){
 if(!g)return -1;int best=-1;float dist=radius*radius;for(int i=0;i<s->nz;i++){const Enemy *e=&s->z[i];float dx=e->x-x,dy=e->y-y,q=dx*dx+dy*dy;if(e->floor!=s->floor||e->hp<=0||(e->down>0)!=prone||q>dist||!reach(g,x,y,e->x,e->y))continue;int delta=(char_direction(dx-dy,dx+dy)-dir+8)%8;if(q>.16f&&delta>1&&delta<7)continue;best=i;dist=q;}return best;
}
static int surv_shove(Survival *s,const unsigned char *g,float x,float y,int dir){
 (void)dir;if(s->dead||s->attack>0)return 0;if(s->stamina<12){s->msg="Too tired to shove";return 0;}g=level_grid(g,s->floor);if(!g)return 0;
 s->attack=.55f;s->stamina-=12;int best=combat_target_direction(s,g,x,y,0,1.65f,dir);if(best<0){s->msg="No standing zombie within reach";return 0;}Enemy *e=&s->z[best];float dx=e->x-x,dy=e->y-y,r=sqrtf(dx*dx+dy*dy);if(r>.01f)move_player(g,&e->x,&e->y,dx/r*.22f*(has_trait(s,28)?1.15f:has_trait(s,29)?.85f:1.f),dy/r*.22f*(has_trait(s,28)?1.15f:has_trait(s,29)?.85f:1.f));e->attack=1.35f;s->windup[best]=0;s->stagger[best]=.35f;e->moving=0;
 /* Fresh survivors retain reliable defensive shoves; exhaustion can turn
  * the same shove into a stagger instead of a guaranteed knockdown. */
 float chance=fminf(100.f, fmaxf(25.f,100.f-fmaxf(0.f,65.f-s->stamina)*1.1f-fmaxf(0.f,s->fatigue-35.f)*.8f+skill_level(s->xp[XP_MELEE])*3.f));
 if(chance>=100.f||randstep(s)%100<chance){e->down=4.f;s->msg="Zombie knocked down - R to stomp";}
 else s->msg="Zombie staggered";return 1;
}
static int surv_stomp(Survival *s,const unsigned char *g,float x,float y,int dir){
 (void)dir;if(s->dead||s->attack>0||s->stamina<8)return 0;g=level_grid(g,s->floor);if(!g)return 0;int best=combat_target_direction(s,g,x,y,1,1.95f,dir);if(best<0)return 0;Enemy *e=&s->z[best];skill_gain(s,XP_MELEE,.5f);s->stamina-=8;s->attack=.65f;/* Closer positioning gives a stronger stomp; no invented head hitbox. */
 e->hp=fmaxf(0,e->hp-(gap2(x,y,e->x,e->y)<.55f*.55f?1.25f:1.f));e->down=fmaxf(e->down,1.f);if(e->hp==0){s->kills++;s->won=area_cleared26(s);s->msg="Zombie killed by stomp";}else s->msg="Stomped zombie - R again";return 1;
}
static float surv_grab_speed(const Survival *s,const unsigned char *g,float x,float y){g=level_grid(g,s->floor);if(!g)return 1.f;int n=0;for(int i=0;i<s->nz;i++){const Enemy *e=&s->z[i];if(e->floor==s->floor&&e->hp>0&&e->down<=0&&gap2(x,y,e->x,e->y)<.7f*.7f&&reach(g,x,y,e->x,e->y))n++;}return n>=2?.45f:n==1?.80f:1.f;}
/* Actions start now, resolve only once at the contact frame. The impact helpers
 * recheck reach and target position; a moving target can evade the swing. */
enum {STRIKE_NONE,STRIKE_HIT,STRIKE_SHOVE,STRIKE_STOMP};
static int combat_begin(Survival *s,int kind,int dir){
 if(s->dead||s->attack>0||s->strike_kind||kind<STRIKE_HIT||kind>STRIKE_STOMP)return 0;
 int w=s->weapon;const Cat111Melee *m=cat111_melee(w);if(m&&kind==STRIKE_HIT&&melee_index111(s,w)<0)return 0;float cost=kind==STRIKE_STOMP?8:kind==STRIKE_SHOVE?12:m?m->cost:w==AXE?16:w==BAT?12:10;
 if(s->stamina<cost){s->msg="Too tired to attack";return 0;}
 s->strike_kind=kind;s->strike_dir=dir;s->strike_weapon=w;s->strike_floor=s->floor;
 s->attack=(kind==STRIKE_STOMP?.65f:kind==STRIKE_SHOVE?.55f:m?m->swing:w==AXE?.72f:w==BAT?.54f:.42f)*(1.f+fmaxf(0,50.f-s->stamina)*.006f+fmaxf(0,s->fatigue-40.f)*.004f);
 s->attack_anim=kind;s->attack_anim_total=s->attack;s->impact_left=s->attack*.44f;s->msg=kind==STRIKE_HIT?"Swinging":kind==STRIKE_SHOVE?"Shoving":"Stomping";return 1;
}
static void combat_advance(Survival *s,const unsigned char *g,float x,float y,float dt){
 s->attack=fmaxf(0,s->attack-dt);if(s->attack<=0&&!s->strike_kind)s->attack_anim=0;if(s->stumble>0)s->stumble=fmaxf(0,s->stumble-dt);
 if(!s->strike_kind)return;s->impact_left-=dt;if(s->impact_left>0)return;
 int kind=s->strike_kind,dir=s->strike_dir,w=s->strike_weapon,fl=s->strike_floor;s->strike_kind=0;
 if(s->dead||s->floor!=fl||(kind==STRIKE_HIT&&s->weapon!=w))return;
 float remaining=s->attack;s->attack=0;int oldkills=s->kills;float oldhp=0;for(int i=0;i<s->nz;i++)oldhp+=s->z[i].hp;
 int connected=0;if(kind==STRIKE_HIT)surv_hit(s,g,x,y,dir);else if(kind==STRIKE_SHOVE)connected=surv_shove(s,g,x,y,dir);else connected=surv_stomp(s,g,x,y,dir);
 float hp=0;for(int i=0;i<s->nz;i++)hp+=s->z[i].hp;if(connected||s->kills!=oldkills||hp<oldhp)s->hit_event=1;
 s->attack=remaining;
}
static int combat_body_block(const Survival *s,const unsigned char *g,float x,float y,float nx,float ny){
 for(int i=0;i<s->nz;i++){const Enemy *e=&s->z[i];if(e->floor!=s->floor||e->hp<=0||e->down>0)continue;
  float before=gap2(x,y,e->x,e->y),after=gap2(nx,ny,e->x,e->y);
  if(after<.40f*.40f&&after+1e-6f<before&&reach(g,nx,ny,e->x,e->y))return 1;}
 return 0;
}
/* Small steps prevent sprinting through a zombie. Tangential and retreating
 * motion remain possible; merely colliding never deals damage. */
static int combat_move(Survival *s,const unsigned char *ground,float *x,float *y,float dx,float dy,int running){
 const unsigned char *g=level_grid(ground,s->floor);if(!g)return 0;
 int n=(int)ceilf(fmaxf(fabsf(dx),fabsf(dy))*16);if(n<1)n=1;dx/=n;dy/=n;int bump=0;
 for(int i=0;i<n;i++){float nx=*x+dx,ny=*y+dy;
  if(step_ok(g,*x,*y,nx,*y)){if(combat_body_block(s,g,*x,*y,nx,*y))bump=1;else *x=nx;}
  if(step_ok(g,*x,*y,*x,ny)){if(combat_body_block(s,g,*x,*y,*x,ny))bump=1;else *y=ny;}}
 if(bump&&running&&s->stumble<=0){s->stumble=.45f;s->msg="Stumbled into a zombie";}
 return bump;
}
static int combat_attack_zombie(Survival *s,const unsigned char *g,int i,float x,float y,float dt){
 Enemy *z=&s->z[i];if(z->floor!=s->floor||z->hp<=0||z->down>0){s->windup[i]=0;return 0;}float q=gap2(x,y,z->x,z->y);
 int close=q<=.92f*.92f&&reach(g,z->x,z->y,x,y);
 z->attack=fmaxf(0,z->attack-dt);
 if(s->stagger[i]>0){s->stagger[i]=fmaxf(0,s->stagger[i]-dt);s->windup[i]=0;z->moving=0;return 1;}
 if(s->windup[i]>0){z->moving=0;s->windup[i]=fmaxf(0,s->windup[i]-dt);
  if(!close){s->windup[i]=0;z->attack=.35f;return 1;}
  if(s->windup[i]>0)return 1;
  int crowd=0;for(int j=0;j<s->nz;j++)if(j!=i&&s->z[j].hp>0&&s->z[j].floor==s->floor&&s->z[j].down<=0&&gap2(x,y,s->z[j].x,s->z[j].y)<1.1f*1.1f&&reach(g,x,y,s->z[j].x,s->z[j].y))crowd++;unsigned r=randstep(s)%100,kind=r<(crowd>=2?40:60)?SCRATCH:r<(crowd>=2?72:90)?CUT:BITE;int part=z->crawler?(randstep(s)%2?LOWERLEG_L:LOWERLEG_R):(int)(randstep(s)%PARTS);unsigned roll=randstep(s);
  z->attack=1.05f;if((s->jacket&&jacket_blocks12(s,part,kind,randstep(s)))||((s->worn12[0]||s->worn12[1]||s->worn12[2]||s->worn12[3]||s->worn12[4]||s->worn12[5]||s->worn12[6])&&wear12_blocks(s,part,kind,randstep(s)))){s->msg="Clothing blocked attack";return 1;}
  int previously_infected=s->body.infected;body_wound(&s->body,part,kind,roll);if(s->infection29==2||(s->infection29==1&&kind!=BITE))s->body.infected=previously_infected;if(part>=UPPERLEG_L&&kind!=SCRATCH&&randstep(s)%100<8){s->body.part[part].fracture=1800;s->body.part[part].splint=0;}s->hp-=(kind==BITE?18:kind==CUT?10:5)*(s->difficulty==2?1.35f:1.f);s->bleeding=body_bleed(&s->body);s->msg=kind==BITE?"Zombie bite!":kind==CUT?"Laceration!":"Scratch!";return 1;
 }
 if(close&&q<=.82f*.82f){z->moving=0;if(z->attack<=0){s->windup[i]=.48f;z->dir=char_direction((x-z->x)-(y-z->y),(x-z->x)+(y-z->y));}return 1;}
 return 0;
}
static float combat_grab_speed(const Survival *s,const unsigned char *ground,float x,float y){
 const unsigned char *g=level_grid(ground,s->floor);if(!g)return 1;int n=0;
 for(int i=0;i<s->nz;i++){const Enemy *e=&s->z[i];if(e->floor==s->floor&&e->hp>0&&e->down<=0&&s->windup[i]>0&&s->windup[i]<.22f&&gap2(x,y,e->x,e->y)<.65f*.65f&&reach(g,x,y,e->x,e->y))n++;}
 return n>=3?.32f:n==2?.55f:n==1?.78f:1.f;
}
/* Reanimation is independent of the respawn menu. Keep identity and floor in the enemy record. */
static int surv_reanimate(Survival *s,const unsigned char *g,float x,float y){
 if(!s->dead||!s->body.infected||s->reanimated||s->nz>=ZMAX)return 0;const unsigned char *pg=level_grid(g,s->floor);if(!pg||getflag(pg,(int)floorf(x),(int)floorf(y))&BLOCK_SOLID)return 0;
 s->z[s->nz++]=(Enemy){.x=x,.y=y,.home_x=x,.home_y=y,.hp=2,.dir=4,.floor=s->floor,.former=1,.down=.65f,.look=char_look(s->female,s->jacket,s->pack)};s->reanimated=1;s->won=0;s->msg="Your former survivor has reanimated";return 1;
}
/* Original zombies remain on their own floor. They can follow a survivor up/down
 * a nearby valid stair link, with a per-enemy cooldown to prevent bouncing. */
static void enemy_other_floor(Enemy *e,const unsigned char *ground,int target,float x,float y,float dt){
 const unsigned char *g=level_grid(ground,e->floor);if(!g)return;e->attack=fmaxf(0,e->attack-dt);e->moving=0;if(e->down>0){e->down=fmaxf(0,e->down-dt);return;}
 int best=-1;float d=81;float tx=e->x,ty=e->y;int direction=target>e->floor?1:-1;
 for(int i=0;i<stair_n;i++){const StairLink *l=&stairs[i];if((direction>0&&l->floor!=e->floor)||(direction<0&&l->floor+1!=e->floor))continue;float a=(direction>0?l->x:l->tx)+.5f,b=(direction>0?l->y:l->ty)+.5f,q=gap2(e->x,e->y,a,b);if(q<d&&gap2(x,y,a,b)<100){best=i;d=q;tx=a;ty=b;}}
 if(best<0)return;static short path[CELLS];static int cached=-1,cf=-1;static unsigned hash=0;unsigned h=2166136261u;for(int j=0;j<CELLS;j++)h=(h^g[j])*16777619u;if(cached!=best||cf!=e->floor||hash!=h){nav_build(path,g,(int)tx,(int)ty);cached=best;cf=e->floor;hash=h;}if(local_cell(e->x,e->y)<0)return;int a=(int)e->x,b=(int)e->y,dist=path[b*SIDE+a];if(dist<0)return;
 if(dist==0&&e->attack<=0){const StairLink *l=&stairs[best];int f=e->floor+direction;float xx=(direction>0?l->tx:l->x)+.5f,yy=(direction>0?l->ty:l->y)+.5f;const unsigned char *dest=level_grid(ground,f);if(dest&&!(getflag(dest,(int)xx,(int)yy)&BLOCK_SOLID)){e->floor=f;e->x=e->home_x=xx;e->y=e->home_y=yy;e->attack=1.5f;}return;}
 if(dist>0){int bd=dist;for(int k=0;k<4;k++){int nx=a+sx4[k],ny=b+sy4[k];if(!edge_ok(g,a,b,nx,ny))continue;int n=path[ny*SIDE+nx];if(n>=0&&n<bd){bd=n;tx=nx+.5f;ty=ny+.5f;}}}
 float dx=tx-e->x,dy=ty-e->y,r=sqrtf(dx*dx+dy*dy);if(r>.03f){float ox=e->x,oy=e->y,step=fminf(r,dt*.85f);move_player(g,&e->x,&e->y,dx/r*step,dy/r*step);e->moving=gap2(ox,oy,e->x,e->y)>1e-7f;if(e->moving){e->dir=char_direction((e->x-ox)-(e->y-oy),(e->x-ox)+(e->y-oy));e->phase+=dt;}}
}
static int surv_notice_radius=10;
/* Hearing is independent of sight. The native main supplies movement noise;
 * a conservative default retains proximity behavior in older host callers. */
static int surv_hear_radius29=6;
static int zombie29_detect(const unsigned char *g,const Enemy *e,float x,float y,int hearing){
 float d=gap2(x,y,e->x,e->y);if(d<=(float)hearing*hearing)return 1;
 return d<=144.f&&reach(g,e->x,e->y,x,y);
}
static void zombie29_sense(Survival *s,const unsigned char *g,float x,float y){
 for(int i=0;i<s->nz;i++){Enemy *e=&s->z[i];int seen=e->hp>0&&e->floor==s->floor&&zombie29_detect(g,e,x,y,surv_hear_radius29);s->sensed29[i]=seen;
  if(seen){s->lastx29[i]=x;s->lasty29[i]=y;s->alert29[i]=5.f;}
 }
}
/* Investigate the last perceived location, not the player's new position.
 * Use bounded local steps, no extra per-zombie flood fill. */
static int zombie29_investigate(const unsigned char *g,const Enemy *e,float x,float y,float *tx,float *ty){
 if(gap2(e->x,e->y,x,y)<.3f*.3f)return 0;if(reach(g,e->x,e->y,x,y)){*tx=x;*ty=y;return 1;}
 int a=(int)e->x,b=(int)e->y;float best=gap2(e->x,e->y,x,y);int found=0;
 for(int k=0;k<4;k++){int u=a+sx4[k],v=b+sy4[k];if(!edge_ok(g,a,b,u,v))continue;float d=gap2(u+.5f,v+.5f,x,y);if(d<best){best=d;*tx=u+.5f;*ty=v+.5f;found=1;}}
 return found;
}
/* Closed-door pursuit is a planning-only grid; all actual movement uses g. */
static unsigned char door11e_grid[CELLS];
static short door11e_dist[CELLS];
static int door11e_target[ZMAX];
static int door11e_valid;
static void door11e_nav(const Survival *s,const unsigned char *g,int x,int y){
 door11e_valid=0;if(s->floor)return;
 int need=0;for(int i=0;i<s->nz;i++){const Enemy *e=&s->z[i];int c=local_cell(e->x,e->y);if(c>=0&&!e->floor&&e->hp>0&&!e->crawler&&e->down<=0&&(s->dist[c]<0||s->dist[c]>surv_notice_radius)&&fabsf(e->x-x-.5f)+fabsf(e->y-y-.5f)<=surv_notice_radius+1){need=1;break;}}
 if(!need)return;memcpy(door11e_grid,g,CELLS);int found=0;
 for(int i=0;i<CELLS;i++){unsigned char v=g[i];if((v&DOOR_N)&&!(v&BLOCK_N)){door11e_grid[i]&=~DOOR_N;found=1;}if((v&DOOR_W)&&!(v&BLOCK_W)){door11e_grid[i]&=~DOOR_W;found=1;}}
 if(found){nav_build(door11e_dist,door11e_grid,x,y);door11e_valid=1;}
}
static int door11e_step(int a,int b,float *tx,float *ty,const unsigned char *g,int *target){
 if(!door11e_valid)return 0;int d=door11e_dist[b*SIDE+a];if(d<=0||d>surv_notice_radius)return 0;
 for(int k=0;k<4;k++){int nx=a+sx4[k],ny=b+sy4[k];if(!edge_ok(door11e_grid,a,b,nx,ny)||door11e_dist[ny*SIDE+nx]!=d-1)continue;
  *tx=nx+.5f;*ty=ny+.5f;int o=nx!=a,c=o?b*SIDE+(nx>a?nx:a):(ny>b?ny:b)*SIDE+a;if(g[c]&(o?DOOR_W:DOOR_N)){*target=c*2+o;/* stand at own side, aligned to door center */*tx=a+.5f;*ty=b+.5f;}return 1;
 }return 0;
}
static int weather_rain(float t){int day=(int)(t/240.f),minute=(480+(int)(t*6))%1440;return day%3==1&&minute>=600&&minute<1080;}
static float outdoor_temp(float t){float minute=fmodf(480.f+t*6.f,1440.f);return 23.f+6.f*cosf((minute-900.f)*6.2831853f/1440.f)-(weather_rain(t)?4.f:0.f);}
static void climate_tick(Survival *s,float dt,int indoor){if(s->dead)return;int rain=!indoor&&weather_rain(s->time);s->wetness=fmaxf(0,fminf(100,s->wetness+dt*(rain?jacket_rain12(s)*wear12_rain(s)*(has_trait(s,5)?.65f:1.f):-.40f)));float ambient=indoor?22.f:outdoor_temp(s->time);float target=37.f+(ambient-23.f)*.035f-s->wetness*.012f+jacket_insulation12(s)+wear12_insulation(s);s->temperature=fmaxf(34,fminf(40,s->temperature+(target-s->temperature)*fminf(1,dt*.015f)));s->pain_relief=fmaxf(0,s->pain_relief-dt);}
static float condition_speed(const Survival *s){return 1.f-fminf(.20f,fmaxf(0,36.5f-s->temperature)*.12f);}

static int enemy_crowded11(const Survival *s,int i,float ox,float oy,float nx,float ny){const Enemy *e=&s->z[i];for(int j=0;j<s->nz;j++){const Enemy *o=&s->z[j];if(j==i||o->hp<=0||o->down>0||o->floor!=e->floor)continue;float after=gap2(nx,ny,o->x,o->y);if(after<.34f*.34f&&after+1e-6f<gap2(ox,oy,o->x,o->y))return 1;}return 0;}
static void surv_tick_calendar(Survival *s,const unsigned char *g,float x,float y,float dt,float calendar,int running){if(s->dead)return;s->time+=calendar;s->ai_clock=fmodf(s->ai_clock+dt,10000.f);food_age_tick(s,calendar);s->shot_noise=fmaxf(0,s->shot_noise-dt);if(s->light){s->charge=fmaxf(0,s->charge-dt*.12f);if(s->charge<=0){s->light=0;s->msg="Flashlight battery depleted";}}combat_advance(s,g,x,y,dt);s->hunger=fmaxf(0,s->hunger-calendar*.22f*(has_trait(s,10)?.75f:has_trait(s,11)?1.35f:1.f));s->thirst=fmaxf(0,s->thirst-calendar*.36f*(has_trait(s,8)?.65f:has_trait(s,9)?1.5f:1.f));s->stamina=fmaxf(0,fminf(100,s->stamina+dt*(running?-10.f*(has_trait(s,1)?.8f:has_trait(s,3)?1.2f:has_trait(s,26)?.65f:has_trait(s,27)?1.1f:1.f):13.f)));if(s->hunger<=0||s->thirst<=0)s->hp-=calendar*2;s->hp-=body_tick_rate(&s->body,calendar,has_trait(s,14)?1.35f:has_trait(s,15)?.65f:1.f);s->bleeding=body_bleed(&s->body);if(s->bleeding==0&&!s->body.infected&&s->hunger>25&&s->thirst>25)s->hp=fminf(100,s->hp+calendar*.08f*(has_trait(s,14)?1.35f:has_trait(s,15)?.65f:1.f));const unsigned char *ground=g;g=level_grid(ground,s->floor);if(!g)return;s->nav_timer-=dt;if(s->nav_timer<=0){nav_build(s->dist,g,(int)x,(int)y);s->nav_timer=.2f;zombie29_sense(s,g,x,y);door11e_nav(s,g,(int)x,(int)y);}
 for(int i=0;i<ZMAX;i++)door11e_target[i]=-1;
 for(int i=0;i<s->nz;i++){Enemy *z=&s->z[i];if(z->hp<=0)continue;s->alert29[i]=fmaxf(0,s->alert29[i]-dt);if(z->floor!=s->floor){s->alert29[i]=0;s->sensed29[i]=0;s->windup[i]=s->stagger[i]=0;enemy_other_floor(z,ground,s->floor,x,y,dt);continue;}if(z->down>0){s->windup[i]=0;z->down=fmaxf(0,z->down-dt);if(gap2(x,y,z->x,z->y)<.48f*.48f&&reach(g,x,y,z->x,z->y))z->down=fmaxf(z->down,.8f);if(z->down<=0&&z->hp<.60f)z->crawler=1;z->moving=0;continue;}if(combat_attack_zombie(s,g,i,x,y,dt))continue;if(local_cell(z->x,z->y)<0){z->moving=0;continue;}int a=(int)z->x,b=(int)z->y,d=s->dist[b*SIDE+a];float tx=z->x,ty=z->y;int chase=s->sensed29[i]&&d>=0&&d<=surv_notice_radius;if(chase){if(d==0){tx=x;ty=y;}else{int best=d;for(int k=0;k<4;k++){int nx=a+sx4[k],ny=b+sy4[k];if(!edge_ok(g,a,b,nx,ny))continue;int n=s->dist[ny*SIDE+nx];if(n>=0&&n<best){best=n;tx=nx+.5f;ty=ny+.5f;}}}}else if(s->sensed29[i]&&!s->floor&&!z->crawler&&door11e_step(a,b,&tx,&ty,g,&door11e_target[i])){chase=1;}else if(s->alert29[i]>0&&zombie29_investigate(g,z,s->lastx29[i],s->lasty29[i],&tx,&ty)){chase=1;}else{float t=s->ai_clock*.37f+i*2.1f;tx=z->home_x+cosf(t)*1.5f;ty=z->home_y+sinf(t)*1.5f;}float dx=tx-z->x,dy=ty-z->y,r=sqrtf(dx*dx+dy*dy),ox=z->x,oy=z->y;if(r>.035f){float step=fminf(r,dt*(chase?1.35f:.48f)*(z->crawler?.38f:1.f));move_player(g,&z->x,&z->y,dx/r*step,dy/r*step);if(gap2(x,y,z->x,z->y)<.40f*.40f&&gap2(x,y,z->x,z->y)<gap2(x,y,ox,oy)){z->x=ox;z->y=oy;}}if(enemy_crowded11(s,i,ox,oy,z->x,z->y)){float nx=z->x,ny=z->y;z->x=ox;z->y=oy;if(!enemy_crowded11(s,i,ox,oy,nx,oy)&&step_ok(g,ox,oy,nx,oy))z->x=nx;else if(!enemy_crowded11(s,i,ox,oy,ox,ny)&&step_ok(g,ox,oy,ox,ny))z->y=ny;}z->moving=gap2(ox,oy,z->x,z->y)>1e-7f;if(z->moving){z->dir=char_direction((z->x-ox)-(z->y-oy),(z->x-ox)+(z->y-oy));z->phase+=dt;}}
 if(s->hp<=0){s->hp=0;s->dead=1;s->strike_kind=0;s->attack=0;s->reanimated=0;s->reanimate_delay=0;s->msg="This is how you died";}}
/* Post-death world update: keep the survivor's statistics frozen, but allow
 * zombies to approach the body, linger, and return to ordinary wandering. */
static void surv_tick(Survival *s,const unsigned char *g,float x,float y,float dt,int running){surv_tick_calendar(s,g,x,y,dt,clock12_delta(dt),running);}
static void surv_dead_tick(Survival *s,const unsigned char *g,float x,float y,float dt,float elapsed){
 if(!s->dead||dt<=0)return;
 s->reanimate_delay=fminf(60.f,s->reanimate_delay+dt);if(s->reanimate_delay>=8.f)surv_reanimate(s,g,x,y);
 const unsigned char *ground=g;g=level_grid(ground,s->floor);if(!g)return;
 s->nav_timer-=dt;if(s->nav_timer<=0){nav_build(s->dist,g,(int)x,(int)y);s->nav_timer=.5f;}
 for(int i=0;i<s->nz;i++){Enemy *z=&s->z[i];if(z->hp<=0)continue;if(z->floor!=s->floor)continue;
  if(z->down>0){z->down=fmaxf(0,z->down-dt);z->moving=0;continue;}
  if(local_cell(z->x,z->y)<0){z->moving=0;continue;}int a=(int)z->x,b=(int)z->y,d=s->dist[b*SIDE+a];float tx=z->x,ty=z->y;
  int chase=!s->reanimated&&elapsed<18.f+i*2.f&&d>=0&&d<=10;
  if(chase&&gap2(x,y,z->x,z->y)<.85f*.85f&&reach(g,z->x,z->y,x,y)){z->moving=0;z->dir=char_direction((x-z->x)-(y-z->y),(x-z->x)+(y-z->y));z->phase+=dt;continue;}
  if(chase){if(d==0){tx=x;ty=y;}else{int best=d;for(int k=0;k<4;k++){int nx=a+sx4[k],ny=b+sy4[k];if(!edge_ok(g,a,b,nx,ny))continue;int n=s->dist[ny*SIDE+nx];if(n>=0&&n<best){best=n;tx=nx+.5f;ty=ny+.5f;}}}}
  else{float t=(s->ai_clock+elapsed)*.37f+i*2.1f;tx=z->home_x+cosf(t)*1.5f;ty=z->home_y+sinf(t)*1.5f;}
  float dx=tx-z->x,dy=ty-z->y,r=sqrtf(dx*dx+dy*dy),ox=z->x,oy=z->y;
  if(r>.035f){float step=fminf(r,dt*(chase?1.1f:.48f));move_player(g,&z->x,&z->y,dx/r*step,dy/r*step);}
  z->moving=gap2(ox,oy,z->x,z->y)>1e-7f;if(z->moving)z->dir=char_direction((z->x-ox)-(z->y-oy),(z->x-ox)+(z->y-oy));z->phase=fmodf(z->phase+dt,3600.f);
 }
}
#endif
