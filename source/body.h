#ifndef PZ_BODY_H
#define PZ_BODY_H
#include <math.h>
#include <string.h>
#include "game_data.h"
enum {HAND_L,HAND_R,FOREARM_L,FOREARM_R,UPPERARM_L,UPPERARM_R,TORSO_UPPER,TORSO_LOWER,HEAD,NECK,GROIN,UPPERLEG_L,UPPERLEG_R,LOWERLEG_L,LOWERLEG_R,FOOT_L,FOOT_R,PARTS};
enum {SCRATCH=1,CUT=2,BITE=4};
typedef struct {float health, scratch,cut,bite,bandage;float contamination;float fracture;int splint;unsigned wounds;} BodyPart;
typedef struct {BodyPart part[PARTS];float infection_time;int infected;} Body;
static const char *body_name(int i){static const char *names[]={"Left hand","Right hand","Left forearm","Right forearm","Left upper arm","Right upper arm","Upper torso","Lower torso","Head","Neck","Groin","Left thigh","Right thigh","Left shin","Right shin","Left foot","Right foot"};return i>=0&&i<PARTS?names[i]:"Unknown";}
static void body_init(Body *b){memset(b,0,sizeof *b);for(int i=0;i<PARTS;i++)b->part[i].health=100;}
static float body_severity(const BodyPart *p){return p->scratch>0||p->cut>0||p->bite>0?(p->bite>0?1.f:p->cut>0?.6f:.25f):0;}
/* Jacket coverage approximates original BloodLocation=Jacket. */
static int body_jacket_blocks(int part,unsigned kind,unsigned roll){return (part==FOREARM_L||part==FOREARM_R||part==UPPERARM_L||part==UPPERARM_R||part==TORSO_UPPER||part==TORSO_LOWER) && roll%100<(kind==BITE?PZ_JACKET_BITE:PZ_JACKET_SCRATCH);}
static void body_wound(Body *b,int i,unsigned kind,unsigned roll){if(i<0||i>=PARTS)return;BodyPart *p=&b->part[i];p->wounds|=kind;p->bandage=0;p->contamination=fmaxf(p->contamination,kind==BITE?15.f:kind==CUT?10.f:3.f);
 if(kind==SCRATCH){p->scratch=fmaxf(p->scratch,10);p->health=fmaxf(0,p->health-8);}else if(kind==CUT){p->cut=fmaxf(p->cut,18);p->health=fmaxf(0,p->health-15);}else if(kind==BITE){p->bite=fmaxf(p->bite,65);p->health=fmaxf(0,p->health-25);}
 if(roll%100<(kind==BITE?100u:kind==CUT?25u:7u))b->infected=1;
}
static int body_bandage(Body *b,int i){if(i<0||i>=PARTS)return 0;BodyPart *p=&b->part[i];if(!p->wounds||p->bandage>0)return 0;p->bandage=PZ_BANDAGE_POWER+0.75f;return 1;}
static int body_remove(Body *b,int i){if(i<0||i>=PARTS||b->part[i].bandage<=0)return 0;b->part[i].bandage=0;return 1;}
static int body_disinfect(Body *b,int i){if(i<0||i>=PARTS||!b->part[i].wounds||b->part[i].contamination<=0)return 0;b->part[i].contamination=0;return 1;}
static float body_bleed(const Body *b){float v=0;for(int i=0;i<PARTS;i++)if(b->part[i].bandage<=0)v+=body_severity(&b->part[i])*.45f;return v;}
static int body_worst(const Body *b){int best=-1;float v=0;for(int i=0;i<PARTS;i++){const BodyPart *p=&b->part[i];float q=body_severity(p);if(p->bandage<=0&&q>v){v=q;best=i;}}return best;}
static float body_speed(const Body *b){float h=100;for(int i=UPPERLEG_L;i<PARTS;i++)h=fminf(h,b->part[i].health);float factor=1;for(int i=UPPERLEG_L;i<PARTS;i++)if(b->part[i].fracture>0)factor=fminf(factor,b->part[i].splint?.75f:.48f);return (.5f+.5f*h/100)*factor;}
/* Rates are native prototype tuning in real seconds, not original Java simulation parity. */
static float body_tick_rate(Body *b,float dt,float recovery){for(int i=0;i<PARTS;i++){BodyPart *p=&b->part[i];float sev=body_severity(p);if(p->fracture>0){p->fracture=fmaxf(0,p->fracture-dt*(p->splint?1.f:.20f)*recovery);if(!p->fracture)p->splint=0;}if(p->bandage>0)p->bandage=fmaxf(0,p->bandage-dt*sev*.025f);if(p->wounds)p->contamination=fmaxf(0,fminf(100,p->contamination+dt*(p->bandage>0?-.025f:.09f)));else p->contamination=0;float heal=dt*recovery*(p->bandage>0?.12f:.025f)*(p->contamination>=50?.65f:1.f);p->scratch=fmaxf(0,p->scratch-heal);p->cut=fmaxf(0,p->cut-heal);p->bite=fmaxf(0,p->bite-heal);p->wounds=(p->scratch>0?SCRATCH:0)|(p->cut>0?CUT:0)|(p->bite>0?BITE:0);if(!p->wounds)p->health=fminf(100,p->health+dt*.15f*recovery);}
 float damage=body_bleed(b)*dt;if(b->infected){b->infection_time+=dt;if(b->infection_time>240)damage+=dt*(b->infection_time>480?1.f:.2f);}return damage;}
static float body_tick(Body *b,float dt){return body_tick_rate(b,dt,1.f);}
#endif
