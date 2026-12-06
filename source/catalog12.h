#ifndef PZ_CATALOG12_H
#define PZ_CATALOG12_H
typedef struct {unsigned short kind;float bite,scratch,insulation,water;unsigned short condition;} Cat12Clothing;
typedef struct {unsigned short kind,result,uses,mode;} Cat12Medical;
typedef struct {unsigned short kind,slot;float bite,scratch,insulation,water;unsigned short condition;} Cat12Wear;
typedef struct {unsigned short kind,skill,tier,pages;} Cat12Book;
typedef struct {unsigned short kind,ammo,capacity;float lo,hi,range;unsigned short condition,chance;} Cat12Gun;
typedef struct {unsigned short gun,kind,ammo,capacity;} Cat12Mag;
#if defined(__has_include)
# if __has_include("catalog12_generated.h")
# include "catalog12_generated.h"
# endif
#endif
#ifndef CAT12_COUNT
#define CAT12_COUNT 0
#define CAT12_CLOTH_N 0
#define CAT12_MED_N 0
static const unsigned char cat12_hash[32]={0};
static const Cat12Clothing cat12_clothes[1]={{0}};
static const Cat12Medical cat12_meds[1]={{0}};
#endif
#ifndef CAT12_WEAR_N
#define CAT12_WEAR_N 0
#define CAT12_BOOK_N 0
static const Cat12Wear cat12_wear[1]={{0}};
static const Cat12Book cat12_books[1]={{0}};
#endif
#ifndef CAT12_GUN_N
#define CAT12_GUN_N 0
static const Cat12Gun cat12_guns[1]={{0}};
#endif
#ifndef CAT12_MAG_N
#define CAT12_MAG_N 0
static const Cat12Mag cat12_mags[1]={{0}};
#endif
static int cat12_ready(void){return CAT12_COUNT>0&&CAT12_COUNT==CAT109_COUNT&&!memcmp(cat12_hash,cat109_hash,32);}
static const Cat12Clothing *cat12_clothing(int kind){if(kind<50||!cat12_ready())return NULL;for(int i=0;i<CAT12_CLOTH_N;i++)if(cat12_clothes[i].kind==kind)return &cat12_clothes[i];return NULL;}
static const Cat12Medical *cat12_medical(int kind){if(kind<50||!cat12_ready())return NULL;for(int i=0;i<CAT12_MED_N;i++)if(cat12_meds[i].kind==kind)return &cat12_meds[i];return NULL;}
static const Cat12Wear *cat12_wearable(int kind){if(kind<50||!cat12_ready())return NULL;for(int i=0;i<CAT12_WEAR_N;i++)if(cat12_wear[i].kind==kind)return cat12_wear+i;return NULL;}
static const Cat12Book *cat12_book(int kind){if(kind<50||!cat12_ready())return NULL;for(int i=0;i<CAT12_BOOK_N;i++)if(cat12_books[i].kind==kind)return cat12_books+i;return NULL;}
static const Cat12Gun *cat12_gun(int k){if(k<50||!cat12_ready())return NULL;for(int i=0;i<CAT12_GUN_N;i++)if(cat12_guns[i].kind==k)return cat12_guns+i;return NULL;}
static const Cat12Mag *cat12_mag_for_gun(int k){if(k<50||!cat12_ready())return NULL;for(int i=0;i<CAT12_MAG_N;i++)if(cat12_mags[i].gun==k)return cat12_mags+i;return NULL;}
static const Cat12Mag *cat12_magazine(int k){if(k<50||!cat12_ready())return NULL;for(int i=0;i<CAT12_MAG_N;i++)if(cat12_mags[i].kind==k)return cat12_mags+i;return NULL;}
#endif
