#ifndef PZ_CATALOG29_H
#define PZ_CATALOG29_H
/* Original distribution lists retained by inferred room use instead of mixing
 * every list into six global pools. Private generated data only. */
enum {ROOM29_NONE,ROOM29_KITCHEN,ROOM29_BEDROOM,ROOM29_BATH,ROOM29_WORKSHOP,ROOM29_COUNT};
#if defined(__has_include)
# if __has_include("catalog29_generated.h")
# include "catalog29_generated.h"
# endif
#endif
#ifndef CAT29_COUNT
#define CAT29_COUNT 0
static const unsigned char cat29_hash[32]={0};
static const Cat11Loot cat29_pool[1]={{0}};
static const uint32_t cat29_start[ROOM29_COUNT*6]={0},cat29_len[ROOM29_COUNT*6]={0};
#endif
static int cat29_ready(void){return CAT29_COUNT>0&&CAT29_COUNT==CAT109_COUNT&&!memcmp(cat29_hash,cat109_hash,32)&&cat27_ready();}
static int cat29_pick(int profile,int kind,uint32_t rng){if(!cat29_ready()||profile<=0||profile>=ROOM29_COUNT||kind<1||kind>6)return -1;unsigned i=profile*6+kind-1,n=cat29_len[i];if(!n)return -1;const Cat11Loot *p=cat29_pool+cat29_start[i];uint32_t r=(uint32_t)(((uint64_t)rng*p[n-1].cumulative)>>32),lo=0,hi=n;while(lo<hi){unsigned m=(lo+hi)/2;if(r<p[m].cumulative)hi=m;else lo=m+1;}return lo<n&&cat27_permitted(p[lo].kind)?p[lo].kind:-1;}
#endif
