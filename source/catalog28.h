#ifndef PZ_CATALOG28_H
#define PZ_CATALOG28_H
/* Original keys are resolved on PC against the immutable registry. */
enum {C28_BAG,C28_ROD,C28_BAIT,C28_GENERATOR,C28_FUEL,C28_EMPTYFUEL,C28_ROLE_COUNT};
typedef struct {uint16_t seed,result;} Cat28Crop;
#if defined(__has_include)
# if __has_include("catalog28_generated.h")
# include "catalog28_generated.h"
# endif
#endif
#ifndef CAT28_COUNT
#define CAT28_COUNT 0
#define CAT28_CROPS 0
#define CAT28_FORAGE 0
#define CAT28_FISH 0
static const unsigned char cat28_hash[32]={0};
static const int cat28_roles[C28_ROLE_COUNT]={-1,-1,-1,-1,-1,-1};
static const Cat28Crop cat28_crops[1]={{0}};
static const uint16_t cat28_forage[1]={0},cat28_fish[1]={0};
#endif
static int cat28_ready(void){return CAT28_COUNT>0&&CAT28_COUNT==CAT109_COUNT&&!memcmp(cat28_hash,cat109_hash,32);}
static int cat28_role(int role){return cat28_ready()&&role>=0&&role<C28_ROLE_COUNT?cat28_roles[role]:-1;}
static int cat28_crop_result(int k){if(k==CABBAGE)return 1;if(!cat28_ready())return 0;for(unsigned i=0;i<CAT28_CROPS;i++)if(cat28_crops[i].result==k)return 1;return 0;}
#endif
