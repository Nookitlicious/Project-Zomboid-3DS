#ifndef PZ_CATALOG11_H
#define PZ_CATALOG11_H
/* Optional private generated data, validated against the original item ID mapping. */
typedef struct {unsigned char edible;float hunger,thirst,fresh,rotten;} Cat11Food;
typedef struct {unsigned short kind;uint32_t cumulative;} Cat11Loot;
typedef struct {const char *name;unsigned short output;unsigned char count;float seconds;unsigned char n;unsigned short kind[4];unsigned char amount[4];unsigned char keep_mask;unsigned char skill_min[8],xp_mode;} Recipe11;
#if defined(__has_include)
# if __has_include("catalog11_generated.h")
# include "catalog11_generated.h"
# endif
#endif
#ifndef CAT11_COUNT
#define CAT11_COUNT 0
#define RECIPE11_COUNT 0
static const unsigned char cat11_hash[32]={0};
static const Cat11Food cat11_foods[1]={{0}};
static const Recipe11 recipe11_rows[1]={{0}};
static const Cat11Loot cat11_loot[1]={{0}};
static const uint32_t cat11_loot_start[6]={0},cat11_loot_len[6]={0};
#endif
#ifndef CAT11_TOOL_ALIASES
static const int cat11_tools[5]={-1,-1,-1,-1,-1};
#endif
static int cat11_ready(void){return CAT11_COUNT>0&&CAT11_COUNT==CAT109_COUNT&&!memcmp(cat11_hash,cat109_hash,32);}
static const Cat11Food *cat11_food(int i){return cat11_ready()&&i>=0&&i<CAT11_COUNT&&cat11_foods[i].edible?cat11_foods+i:NULL;}
static int recipe11_count(void){return cat11_ready()?RECIPE11_COUNT:0;}
static const Recipe11 *recipe11_at(int i){return i>=0&&i<recipe11_count()?recipe11_rows+i:NULL;}
/* Sample the original weights within a supported generic container pool. */
static int cat11_pick_loot(int container,uint32_t random){if(!cat11_ready()||container<1||container>6)return -1;unsigned a=cat11_loot_start[container-1],n=cat11_loot_len[container-1];if(!n)return -1;const Cat11Loot *pool=cat11_loot+a;uint32_t total=pool[n-1].cumulative;if(!total)return -1;uint32_t r=(uint32_t)(((uint64_t)random*total)>>32);unsigned lo=0,hi=n;while(lo<hi){unsigned m=lo+(hi-lo)/2;if(r<pool[m].cumulative)hi=m;else lo=m+1;}return lo<n?pool[lo].kind:-1;}
#endif
