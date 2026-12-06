#ifndef PZ_PROJECTS23_H
#define PZ_PROJECTS23_H
/* Persistent ground-floor construction and gardening. Native time scales and
 * recipes are simplified; original sprite and item definitions are local. */
enum {PROJ_WALL=1,PROJ_FENCE,PROJ_FLOOR,PROJ_REMOVE,PROJ_PLANT,PROJ_WATER,PROJ_HARVEST,PROJ_CLEAR,PROJ_SANDWICH,PROJ_TUNA,PROJ_SPLINT,PROJ_SHEET,PROJ_APPLY_SPLINT};
static int built_find(const Survival *s,int cell,int orient,int floor){for(int i=0;i<s->build_n;i++)if(s->built[i].cell==cell&&(floor?s->built[i].kind==BUILT_FLOOR:s->built[i].kind!=BUILT_FLOOR&&s->built[i].orient==orient))return i;return -1;}
static int garden_find(const Survival *s,int cell){for(int i=0;i<s->garden_n;i++)if(s->garden[i].cell==cell)return i;return -1;}
static int project_cell(float x,float y){int a=(int)floorf(x),b=(int)floorf(y);return a>=0&&a<SIDE&&b>=0&&b<SIDE?b*SIDE+a:-1;}
static int project_planks(int op){return op==PROJ_WALL?3:op==PROJ_FENCE?2:1;}
static int project_valid(const Survival *s,const unsigned char *g,const unsigned char *orig,const int *rooms,const unsigned char *surfaces,int cell,int op,int orient,int part){
 if(s->dead||orient<0||orient>1)return 0;
 if(op>=PROJ_SANDWICH){switch(op){case PROJ_SANDWICH:{int a=inv_find(s,inv_first(s,BREAD)),b=inv_find(s,inv_first(s,CHEESE));return a>=0&&b>=0&&s->items[a].age<food_rotten(BREAD)&&s->items[b].age<food_rotten(CHEESE);}case PROJ_TUNA:return s->bag[TUNA]&&has_tool11(s,OPENER);case PROJ_SPLINT:return material27_count(s,PLANK)&&material27_count(s,CLOTH);case PROJ_SHEET:return material27_count(s,SHEET);case PROJ_APPLY_SPLINT:return part>=UPPERLEG_L&&part<PARTS&&s->bag[SPLINT]&&s->body.part[part].fracture>0&&!s->body.part[part].splint;default:return 0;}}
 if(s->floor||cell<0||cell>=CELLS||getflag(g,cell%SIDE,cell/SIDE)&BLOCK_SOLID)return 0;
 int p=garden_find(s,cell);
 if(op==PROJ_PLANT)return p<0&&s->garden_n<GARDEN_MAX&&rooms[cell]<0&&surfaces[cell]==1&&has_tool11(s,TROWEL)&&material27_count(s,SEEDS)&&built_find(s,cell,0,1)<0;
 if(op==PROJ_WATER)return p>=0&&s->bag[WATER]&&s->garden[p].water<95;
 if(op==PROJ_HARVEST)return p>=0&&s->garden[p].growth>=1.f;
 if(op==PROJ_CLEAR)return p>=0&&has_tool11(s,TROWEL);
 if(op==PROJ_REMOVE)return has_tool11(s,HAMMER)&&(built_find(s,cell,orient,0)>=0||built_find(s,cell,0,1)>=0);
 if(op<PROJ_WALL||op>PROJ_FLOOR||s->build_n>=BUILD_MAX||!has_tool11(s,HAMMER)||material27_count(s,PLANK)<project_planks(op)||!material27_count(s,NAILS))return 0;
 if(op==PROJ_FLOOR)return p<0&&built_find(s,cell,0,1)<0;
 int x=cell%SIDE,y=cell/SIDE,bit=orient?BLOCK_W:BLOCK_N,door=orient?DOOR_W:DOOR_N;
 if((orient?!x:!y)||orig[cell]&(bit|door)||g[cell]&(bit|door)||world_edges[cell*2+orient])return 0;
 int other=cell-(orient?1:SIDE);if(g[other]&BLOCK_SOLID)return 0;
 return built_find(s,cell,orient,0)<0;
}
static const char *project_name(int op){static const char *n[]={"","Building wall","Building fence","Laying wooden floor","Dismantling construction","Planting cabbage","Watering crops","Harvesting cabbage","Clearing plot","Preparing sandwich","Opening tuna can","Crafting splint","Ripping sheet","Applying splint"};return op>=1&&op<=PROJ_APPLY_SPLINT?n[op]:"Working";}
static int project_start(TimedAction *q,Survival *s,const unsigned char *g,const unsigned char *orig,const int *rooms,const unsigned char *surfaces,float x,float y,int op,int orient,int part){int cell=project_cell(x,y);if(q->type||!project_valid(s,g,orig,rooms,surfaces,cell,op,orient,part)){s->msg="Requirements not met - check tools, materials and location";return 0;}if(!q_start(q,s,Q_PROJECT,cell,0))return 0;q->all=op;q->dest=orient;q->fx=part;q->left=q->total=op<=PROJ_REMOVE?4.f:op==PROJ_PLANT?3.f:2.f;s->msg=project_name(op);return 1;}
/* Preflight input removal and product placement together; on failure nothing changes. */
static int project_recipe(Survival *s,int a,int b,int result,int count){static Survival trial;trial=*s;float age=0;if(a>=0){if(!material27_count(&trial,a))return 0;int i=inv_find(&trial,material27_first(&trial,a));if(food_rotten(a)>0)age=fmaxf(age,trial.items[i].age/food_rotten(a));if(!material27_remove(&trial,a))return 0;}if(b>=0){if(!material27_count(&trial,b))return 0;int i=inv_find(&trial,material27_first(&trial,b));if(food_rotten(b)>0)age=fmaxf(age,trial.items[i].age/food_rotten(b));if(!material27_remove(&trial,b))return 0;}for(int i=0;i<count;i++){if(!inv_add(&trial,result))return 0;trial.items[trial.item_count-1].age=age*food_rotten(result);}*s=trial;return 1;}
static int project_tick(TimedAction *q,Survival *s,unsigned char *g,const unsigned char *orig,const int *rooms,const unsigned char *surfaces,float x,float y,float dt,int moving){
 if(q->type!=Q_PROJECT)return 0;int op=q->all,cell=q->target,o=q->dest,part=q->fx;
 if(moving||s->hp<q->hp-.5f||project_cell(x,y)!=cell||!project_valid(s,g,orig,rooms,surfaces,cell,op,o,part)){q_cancel(q,s);return 0;}
 q->hp=s->hp;q->left-=dt;if(q->left>0)return 0;memset(q,0,sizeof *q);int p=garden_find(s,cell),ok=1;
 switch(op){case PROJ_WALL:case PROJ_FENCE:case PROJ_FLOOR:
  for(int i=0;i<project_planks(op);i++)material27_remove(s,PLANK);material27_remove(s,NAILS);s->built[s->build_n++]=(Built){cell,op,o};if(op!=PROJ_FLOOR)g[cell]|=o?BLOCK_W:BLOCK_N;skill_gain(s,XP_CRAFT,5);s->nav_timer=0;break;
 case PROJ_REMOVE:{int i=built_find(s,cell,o,0);if(i<0)i=built_find(s,cell,0,1);if(!inv_add(s,PLANK)){ok=0;break;}Built b=s->built[i];if(b.kind!=BUILT_FLOOR)g[cell]&=~(b.orient?BLOCK_W:BLOCK_N);s->built[i]=s->built[--s->build_n];s->nav_timer=0;skill_gain(s,XP_CRAFT,1);break;}
 case PROJ_PLANT:material27_remove(s,SEEDS);s->garden[s->garden_n++]=(Garden){cell,0,20};skill_gain(s,XP_FARM,2);break;
 case PROJ_WATER:if(inv_convert(s,inv_first(s,WATER),EMPTY_BOTTLE))s->garden[p].water=fminf(100,s->garden[p].water+65);else ok=0;break;
 case PROJ_HARVEST:if(project_recipe(s,-1,-1,CABBAGE,3)){s->garden[p]=s->garden[--s->garden_n];skill_gain(s,XP_FARM,5);}else ok=0;break;
 case PROJ_CLEAR:s->garden[p]=s->garden[--s->garden_n];break;
 case PROJ_SANDWICH:ok=project_recipe(s,BREAD,CHEESE,SANDWICH,1);if(ok)skill_gain(s,XP_COOK,3);break;
 case PROJ_TUNA:ok=inv_convert(s,inv_first(s,TUNA),TUNA_OPEN);if(ok)skill_gain(s,XP_COOK,1);break;
 case PROJ_SPLINT:ok=project_recipe(s,PLANK,CLOTH,SPLINT,1);if(ok)skill_gain(s,XP_CRAFT,2);break;
 case PROJ_SHEET:ok=project_recipe(s,SHEET,-1,CLOTH,3);if(ok)skill_gain(s,XP_CRAFT,1);break;
 case PROJ_APPLY_SPLINT:if(s->bag[SPLINT]&&s->body.part[part].fracture>0&&!s->body.part[part].splint){inv_remove_kind(s,SPLINT);s->body.part[part].splint=1;skill_gain(s,XP_FIRST_AID,4);}else ok=0;break;
 default:ok=0;break;}
 s->msg=ok?"Action completed":"Inventory full or requirements changed";return ok?op:0;
}
static void garden_tick(Survival *s,float dt,int rain){for(int i=0;i<s->garden_n;i++){Garden *p=&s->garden[i];p->water=fmaxf(0,fminf(100,p->water+dt*(rain?.5f:-.045f)));if(p->water>=25)p->growth=fminf(1,p->growth+dt/(240.f*10.f));}}
#endif
