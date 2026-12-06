#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static int find_kind(const char *name){for(int i=50;i<ITEMS;i++)if(!strcmp(item_name(i),name))return i;return -1;}
int main(void){g12_new(123);surv.trait=surv.traits=surv.occupation=0;int a=find_kind("MaterialA"),b=find_kind("MaterialB"),tool=find_kind("Tool"),product=find_kind("ResultA");assert(recipe11_count()==4);assert(inv_add(&surv,b)&&inv_add(&surv,b)&&inv_add(&surv,tool));assert(!recipe11_can(&surv,2)&&!recipe11_can(&surv,3));surv.xp[XP_COOK]=skill_threshold12[2];assert(!recipe11_can(&surv,2)&&recipe11_can(&surv,3));float xp=surv.xp[XP_CRAFT];assert(recipe11_execute(&surv,3)&&surv.bag[b]==0&&surv.bag[tool]==1&&surv.bag[product]==1&&surv.xp[XP_CRAFT]==xp);puts("PASS: native alternative choice, skill gating, retained tools and explicit no-XP reward");return 0;}
