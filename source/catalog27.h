#ifndef PZ_CATALOG27_H
#define PZ_CATALOG27_H
/* Supplemental non-vehicle loot and native material roles. No registry ID,
 * save or texture format changes. Binary search uses immutable metadata. */
typedef struct {uint16_t role,kind;} Cat27Alias;
#if defined(__has_include)
# if __has_include("catalog27_generated.h")
# include "catalog27_generated.h"
# endif
#endif
#ifndef CAT27_COUNT
#define CAT27_COUNT 0
#define CAT27_ALIAS_N 0
static const unsigned char cat27_hash[32]={0},cat27_allowed[1]={0};
static const Cat11Loot cat27_loot[1]={{0}};
static const uint32_t cat27_start[6]={0},cat27_len[6]={0},cat27_rare_start[6]={0},cat27_rare_len[6]={0};
static const uint16_t cat27_rare[1]={0};
static const Cat27Alias cat27_aliases[1]={{0}};
#endif
static int cat27_ready(void){return CAT27_COUNT>0&&CAT27_COUNT==CAT109_COUNT&&!memcmp(cat27_hash,cat109_hash,32);}
static int cat27_permitted(int k){return k>=0&&(k<ITEMS_BUILTIN||(cat27_ready()&&k<ITEMS_BUILTIN+CAT109_COUNT&&cat27_allowed[k-ITEMS_BUILTIN]));}
static int cat27_pick(int category,uint32_t random,int rare){if(!cat27_ready()||category<0||category>=6)return -1;uint32_t n=cat27_rare_len[category];if(rare&&n){int k=cat27_rare[cat27_rare_start[category]+(uint32_t)(((uint64_t)random*n)>>32)];return cat27_permitted(k)?k:-1;}n=cat27_len[category];if(!n){if(!rare&&cat27_rare_len[category])return cat27_pick(category,random,1);return -1;}const Cat11Loot *p=cat27_loot+cat27_start[category];uint32_t r=(uint32_t)(((uint64_t)random*p[n-1].cumulative)>>32),lo=0,hi=n;while(lo<hi){unsigned m=lo+(hi-lo)/2;if(r<p[m].cumulative)hi=m;else lo=m+1;}return lo<n&&cat27_permitted(p[lo].kind)?p[lo].kind:-1;}
static int cat27_role(int role,int kind){if(role==kind)return 1;if(!cat27_ready())return 0;for(unsigned i=0;i<CAT27_ALIAS_N;i++)if(cat27_aliases[i].role==role&&cat27_aliases[i].kind==kind)return 1;return 0;}
#endif
