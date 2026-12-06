#ifndef PZ_CATALOG111_H
#define PZ_CATALOG111_H
/* Sparse private action metadata, independently bound to the stable registry. */
typedef struct {unsigned short kind,result;float seconds,fresh,rotten;} Cat111Cook;
typedef struct {unsigned short kind;float seconds,fresh,rotten,hunger,thirst;} Cat111Inplace;
typedef struct {unsigned short kind,result;float thirst,hunger;} Cat111Drink;
typedef struct {unsigned short full,empty,uses;} Cat111Water;
typedef struct {unsigned short kind;float lo,hi,range;unsigned short condition,chance;float swing,cost;} Cat111Melee;
#if defined(__has_include)
# if __has_include("catalog111_generated.h")
# include "catalog111_generated.h"
# endif
#endif
#ifndef CAT111_COUNT
#define CAT111_COUNT 0
#define CAT111_COOK_N 0
#define CAT111_DRINK_N 0
#define CAT111_MED_N 0
#define CAT111_WATER_N 0
#define CAT111_MELEE_N 0
static const Cat111Melee cat111_melees[1]={{0}};
static const Cat111Water cat111_waters[1]={{0}};
static const unsigned short cat111_med[1]={0};
static const unsigned char cat111_hash[32]={0};
static const Cat111Cook cat111_cooks[1]={{0}};
static const Cat111Drink cat111_drinks[1]={{0}};
#endif
#ifndef CAT111_INPLACE_N
#define CAT111_INPLACE_N 0
static const Cat111Inplace cat111_inplaces[1]={{0}};
#endif
static int cat111_ready(void){return CAT111_COUNT>0&&CAT111_COUNT==CAT109_COUNT&&!memcmp(cat111_hash,cat109_hash,32);}
static const Cat111Cook *cat111_cook(int k){if(k<50||!cat111_ready())return NULL;unsigned lo=0,hi=CAT111_COOK_N;while(lo<hi){unsigned m=lo+(hi-lo)/2;if(cat111_cooks[m].kind<k)lo=m+1;else hi=m;}return lo<CAT111_COOK_N&&cat111_cooks[lo].kind==k?cat111_cooks+lo:NULL;}
static const Cat111Drink *cat111_drink(int k){if(k<50||!cat111_ready())return NULL;unsigned lo=0,hi=CAT111_DRINK_N;while(lo<hi){unsigned m=lo+(hi-lo)/2;if(cat111_drinks[m].kind<k)lo=m+1;else hi=m;}return lo<CAT111_DRINK_N&&cat111_drinks[lo].kind==k?cat111_drinks+lo:NULL;}
static int cat111_bandage(int k){if(k<50||!cat111_ready())return 0;for(int i=0;i<CAT111_MED_N;i++)if(cat111_med[i]==k)return 1;return 0;}
static const Cat111Water *cat111_water(int k){if(k<50||!cat111_ready())return NULL;for(int i=0;i<CAT111_WATER_N;i++)if(cat111_waters[i].full==k||cat111_waters[i].empty==k)return cat111_waters+i;return NULL;}
static const Cat111Melee *cat111_melee(int k){if(k<50||!cat111_ready())return NULL;unsigned lo=0,hi=CAT111_MELEE_N;while(lo<hi){unsigned m=lo+(hi-lo)/2;if(cat111_melees[m].kind<k)lo=m+1;else hi=m;}return lo<CAT111_MELEE_N&&cat111_melees[lo].kind==k?cat111_melees+lo:NULL;}
static const Cat111Inplace *cat111_inplace(int k){if(k<50||!cat111_ready())return NULL;unsigned lo=0,hi=CAT111_INPLACE_N;while(lo<hi){unsigned m=lo+(hi-lo)/2;if(cat111_inplaces[m].kind<k)lo=m+1;else hi=m;}return lo<CAT111_INPLACE_N&&cat111_inplaces[lo].kind==k?cat111_inplaces+lo:NULL;}
#endif
