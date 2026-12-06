#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static void setup(int i,int x,int y){W10Chunk *c=chunks+i;c->state=2;c->x=x;c->y=y;memset(c->grid,0,sizeof c->grid);memset(c->meta,0,sizeof c->meta);memset(c->links,127,sizeof c->links);}
int main(void){
 assert(menu109_hit(5,12,36)==0&&menu109_hit(5,116,93)==4&&menu109_hit(6,170,36)==1);int d=0,r0=0;menu109_preset(3,&d,&r0);assert(d==2&&r0==0);
 info.chunks=20;info.pages=1;setup(0,30,10);setup(1,31,10);double px=309.5,py=104.5;int dir=0;g12_new(555);ui_reset();
 // Same square, diagonal reach, solid corner and floor isolation.
 chunks[0].meta[49]=2;ui_sync19(px,py);assert(g109_water_near(px,py));surv.thirst=25;assert(g109_water_use(px,py,0,0)&&surv.thirst==60);
 chunks[0].meta[49]=0;chunks[1].meta[50]=2;ui_sync19(px,py);assert(g109_water_near(px,py));
 chunks[1].grid[40]=DOOR_W;chunks[0].grid[59]=BLOCK_N;ui_sync19(px,py);assert(!g109_water_near(px,py));assert(g12_door(px+.2,py)==1);ui_sync19(px,py);assert(g109_water_near(px,py));
 surv.floor=1;assert(!g109_water_near(px,py));surv.floor=0;
 assert(inv_add(&surv,EMPTY_BOTTLE));assert(inv_add(&surv,EMPTY_BOTTLE));unsigned first=inv_first(&surv,EMPTY_BOTTLE),chosen=surv.items[surv.item_count-1].id;assert(first!=chosen);assert(g109_water_use(px,py,1,chosen));assert(surv.items[inv_find(&surv,chosen)].kind==WATER&&surv.items[inv_find(&surv,first)].kind==EMPTY_BOTTLE);
 // Stairs traverse a cross-chunk link using actual position and stick input.
 chunks[0].links[4*49]=1;chunks[0].links[4*49+1]=0;chunks[1].links[4*(100+40)+2]=-1;chunks[1].links[4*(100+40)+3]=0;px=309.8;ui_sync19(px,py);
 assert(stair109_step(&px,&py,.10f,0,1));assert(stair109.active&&stair109_height()>0&&px>309.8&&!queue.type);double before=px;float h=stair109_height();assert(stair109_step(&px,&py,0,0,1)&&px==before&&stair109_height()==h);assert(stair109_step(&px,&py,-.10f,0,1));assert(px<before);while(stair109.active)assert(stair109_step(&px,&py,-.10f,0,1));assert(surv.floor==0&&fabs(px-309.8)<1e-5);
 assert(stair109_step(&px,&py,.1f,0,1));chunks[1].grid[140]=BLOCK_SOLID;before=px;assert(stair109_step(&px,&py,.1f,0,1)&&px==before);chunks[1].grid[140]=0;
 assert(g12_checkpoint("mid.sav",px,py,dir));assert(g12_load("mid.sav",&px,&py,&dir));ui_reset();assert(surv.floor==0&&fabs(px-309.8)<1e-5);ui_sync19(px,py);
 for(int i=0;i<100&&surv.floor==0;i++){assert(stair109_step(&px,&py,.1f,0,1));ui_sync19(px,py);}assert(surv.floor==1&&!stair109.active&&fabs(px-310.5)<1e-5);
 px=310.2;ui_sync19(px,py);for(int i=0;i<100&&surv.floor==1;i++)assert(stair109_step(&px,&py,-.1f,0,1));assert(surv.floor==0&&fabs(px-309.5)<1e-5);
 // New pantry items usable, loot pool bounded, counts reconstructed on save.
 assert(inv_add(&surv,CRISPS));surv.hunger=50;unsigned id=inv_first(&surv,CRISPS);assert(q_item(&queue,&surv,id));q_tick(&queue,&surv,sim_grid,sim_base[0],px-ox,py-oy,10,0,0);assert(surv.hunger>50&&!surv.bag[CRISPS]);assert(inv_add(&surv,CRACKERS));
 assert(g12_checkpoint("new.sav",px,py,dir));g12_new(42);assert(g12_load("new.sav",&px,&py,&dir)&&surv.bag[CRACKERS]==1);unsigned r=77;int hits=0;for(int i=0;i<100;i++){int k=l15_weighted_loot(&r,4);assert(k>=0&&k<ITEMS);hits+=k>=ITEMS_V3;}assert(hits);
 if(CAT109_COUNT){assert(CAT109_COUNT>=2);assert(inv_add(&surv,ITEMS_BUILTIN));assert(!q_item(&queue,&surv,inv_first(&surv,ITEMS_BUILTIN)));assert(inv_add(&surv,ITEMS_BUILTIN+1));surv.hunger=50;assert(q_item(&queue,&surv,inv_first(&surv,ITEMS_BUILTIN+1)));q_tick(&queue,&surv,sim_grid,sim_base[0],px-ox,py-oy,10,0,0);assert(surv.hunger>50);assert(g12_checkpoint("cat.sav",px,py,dir));g12_new(44);assert(g12_load("cat.sav",&px,&py,&dir)&&surv.bag[ITEMS_BUILTIN]);FILE *f=fopen("cat.sav","r+b");assert(f&&!fseek(f,-1,SEEK_END));int ch=fgetc(f);assert(ch!=EOF&&!fseek(f,-1,SEEK_END));fputc(ch^1,f);fclose(f);assert(!g12_load("cat.sav",&px,&py,&dir));}
 puts("PASS: marked water reach, closed/open doors, diagonal blocking, floor isolation, selected bottle; movement-driven stairs stop/reverse/blocked landing/cross-chunk/save at entry; new food and save; optional registry and hash mismatch");return 0;
}
