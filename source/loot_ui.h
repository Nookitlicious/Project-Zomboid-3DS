#ifndef PZ_LOOT_UI_H
#define PZ_LOOT_UI_H
#include "survival.h"
/* Stable slots: snapshot only while menus pause simulation. */
static int loot_visible(const Survival *s,const unsigned char *g,float x,float y,int *out){int n=0;for(int i=0;i<s->nl;i++){const Loot *l=&s->l[i];if(!l->used&&l->floor==s->floor&&loot_reachable(level_grid(g,s->floor),x,y,l))out[n++]=i;}return n;}
static int loot_take(Survival *s,const unsigned char *g,float x,float y,int index){if(s->dead||index<0||index>=s->nl)return 0;Loot *l=&s->l[index];if(l->used||l->floor!=s->floor||!loot_reachable(level_grid(g,s->floor),x,y,l))return 0;return surv_collect(s,l);}
static int loot_all(Survival *s,const unsigned char *g,float x,float y){int n=0;for(int i=0;i<s->nl;i++)n+=loot_take(s,g,x,y,i);if(n)s->msg="Supplies transferred";return n;}
static void craft_bandage(Survival *s){if(s->dead)return;if(!material27_count(s,CLOTH)){s->msg="Need a cloth scrap";return;}if(!inv_add(s,MED)){s->msg="Inventory full";return;}material27_remove(s,CLOTH);s->msg="Crafted a bandage";}
#endif
