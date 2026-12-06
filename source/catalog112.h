#ifndef PZ_CATALOG112_H
#define PZ_CATALOG112_H
typedef struct {unsigned short kind;float capacity,reduction;} Cat112Pack;
#if defined(__has_include)
# if __has_include("catalog112_generated.h")
# include "catalog112_generated.h"
# endif
#endif
#ifndef CAT112_COUNT
#define CAT112_COUNT 0
#define CAT112_PACK_N 0
static const unsigned char cat112_hash[32]={0};
static const Cat112Pack cat112_packs[1]={{0}};
#endif
static const Cat112Pack *cat112_pack(int k){if(k<ITEMS_BUILTIN||!CAT112_COUNT||CAT112_COUNT!=CAT109_COUNT||memcmp(cat112_hash,cat109_hash,32))return NULL;unsigned lo=0,hi=CAT112_PACK_N;while(lo<hi){unsigned m=lo+(hi-lo)/2;if(cat112_packs[m].kind<k)lo=m+1;else hi=m;}return lo<CAT112_PACK_N&&cat112_packs[lo].kind==k?cat112_packs+lo:NULL;}
#endif
