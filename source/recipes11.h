#ifndef PZ_RECIPES11_H
#define PZ_RECIPES11_H
/* Simple recipes consume selected ingredient quantities from both carried stores.
 * Preflight checks capacity and counts before any mutation; only plain imported
 * items participate, avoiding built-in equipment state and drainable semantics. */
static int recipe11_plan(const Survival *s,int index,unsigned ids[32],int *num){
 const Recipe11 *r=recipe11_at(index);*num=0;if(!r||s->dead||r->n<1||r->n>4||r->output<ITEMS_BUILTIN||r->output>=ITEMS||!r->count||r->count>INV_MAX||!cat109[r->output-ITEMS_BUILTIN].usable)return 0;
 for(int i=0;i<8;i++)if(r->skill_min[i]>skill_level(s->xp[i]))return 0;
 float removed=0;for(int k=0;k<r->n;k++){int kind=r->kind[k],need=r->amount[k];if(kind<ITEMS_BUILTIN||kind>=ITEMS||kind==r->output||need<1||need>16)return 0;for(int j=0;j<k;j++)if(r->kind[j]==kind)return 0;for(int i=0;i<s->item_count&&need;i++)if(s->items[i].kind==kind&&(!cat111_melee(kind)||s->items[i].age<cat111_melee(kind)->condition)&&(!cat12_wearable(kind)||s->items[i].age<cat12_wearable(kind)->condition)&&(!cat12_gun(kind)||s->items[i].age<cat12_gun(kind)->condition)&&(!(food_rotten(kind)>0)||food12_age(kind,s->items[i].age)<food_rotten(kind))&&((r->keep_mask&(1u<<k))||(!gun27_mag_locked(s,kind)&&kind!=pack_kind112(s->pack)&&kind!=s->weapon&&(!(s->gun||s->rounds)||kind!=gun12_kind(s->gun))&&kind!=s->secondary&&kind!=jacket_kind12(s->jacket)&&!wear12_is(s,s->items[i].id)))){if(!(r->keep_mask&(1u<<k))){if(*num>=32)return 0;ids[(*num)++]=s->items[i].id;if(!s->items[i].in_pack)removed+=item_weight(kind);}need--;}if(need)return 0;}
 return *num>0&&s->item_count-*num+r->count<=INV_MAX&&s->next_id<=UINT32_MAX-r->count&&storage_weight(s,0)-removed+item_weight(r->output)*r->count<=storage_cap(0)+.0005f;
}
static int recipe11_can(const Survival *s,int index){unsigned ids[32];int n;return recipe11_plan(s,index,ids,&n);}
static int recipe11_execute(Survival *s,int index){unsigned ids[32];int n;const Recipe11 *r=recipe11_at(index);if(!recipe11_plan(s,index,ids,&n)){s->msg="Missing materials or inventory space";return 0;}
 /* Use a bounded static transaction: no inventory/equipment changes on failure. */
 static Survival trial;trial=*s;
 float age=0;for(int i=0;i<n;i++){int j=inv_find(&trial,ids[i]);if(j<0)goto rollback;int k=trial.items[j].kind;float rotten=food_rotten(k);if(rotten>0)age=fmaxf(age,food12_age(k,trial.items[j].age)/rotten);if(!inv_remove(&trial,ids[i]))goto rollback;}
 for(int i=0;i<r->count;i++){if(!inv_add(&trial,r->output))goto rollback;if(food_rotten(r->output)>0)trial.items[trial.item_count-1].age=age*food_rotten(r->output);}
 for(int i=0;i<5;i++)if(inv_find(&trial,trial.hot[i])<0)trial.hot[i]=0;
 if(r->xp_mode!=1)skill_gain(&trial,XP_CRAFT,2.f);trial.msg="Recipe crafted";*s=trial;return 1;
 rollback:s->msg="Craft cancelled";return 0;
}
#endif
