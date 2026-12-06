#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
#include "survival28_ids.h"
static void setup(void){ox=300;oy=100;sim_valid=1;memset(sim_grid,0,sizeof sim_grid);memset(sim_meta,0,sizeof sim_meta);memset(sim_base,0,sizeof sim_base);memset(chunks,0,sizeof chunks);chunks[0].x=30;chunks[0].y=10;chunks[0].state=2;}
int main(void){assert(cat29_ready());info.chunks=20;g12_new(77);setup();
 unsigned low=0,normal=0,high=0;for(unsigned i=0;i<100;i++){low+=population29(0,i<<16,0);normal+=population29(1,i<<16,0);high+=population29(2,i<<16,0);assert(!population29(3,i<<16,1));}assert(low==20&&normal==70&&high==100);
 Enemy e={.x=4.5,.y=4.5,.hp=1};assert(zombie29_detect(sim_grid,&e,6.5,4.5,0));sim_grid[4*SIDE+5]=BLOCK_W;assert(!zombie29_detect(sim_grid,&e,6.5,4.5,0));assert(zombie29_detect(sim_grid,&e,6.5,4.5,3));surv.nz=1;surv.z[0]=e;surv_hear_radius29=3;zombie29_sense(&surv,sim_grid,6.5,4.5);assert(surv.alert29[0]==5&&surv.lastx29[0]==6.5);surv_hear_radius29=0;zombie29_sense(&surv,sim_grid,7.5,4.5);assert(!surv.sensed29[0]&&surv.lastx29[0]==6.5);
 int c=4*SIDE+4,n=c+1;sim_meta[0][c]=1|(6<<2);sim_meta[0][n]=1|(4<<2);assert(room29_profile(4,4,0,6)==ROOM29_KITCHEN);chunks[0].room_edges[45/2]=2u<<6;assert(room29_profile(4,4,0,6)==ROOM29_NONE);memset(chunks[0].room_edges,0,200);sim_base[0][n]=DOOR_W;assert(room29_profile(4,4,0,6)==ROOM29_NONE);assert(cat29_pick(ROOM29_KITCHEN,4,0)>=ITEMS_BUILTIN);
 memset(sim_grid,0,sizeof sim_grid);memset(sim_base,0,sizeof sim_base);int id=(4*SIDE+5)*2+1;sim_base[0][id/2]=sim_grid[id/2]=DOOR_W;assert(board29_nearest(4.5,4.5,1)==id&&board29_nearest(4.5,4.5,3)==-1);board_sheet=(C2D_SpriteSheet)1;assert(inv_add(&surv,I28_HAMMER)&&inv_add(&surv,I28_PLANK)&&inv_add(&surv,I28_NAILS));assert(l15_board_start(4.5,4.5,1));l15_board_tick(4.5,4.5,20,0);assert(surv.boards[id]==1&&!surv.bag[I28_PLANK]&&!surv.bag[I28_NAILS]);sim_meta[0][4*SIDE+4]=1;assert(g12_door(304.5,104.5)==-2&&!strcmp(surv.msg,"Door barricaded"));assert(l15_board_start(4.5,4.5,2));l15_board_tick(4.5,4.5,20,0);assert(!surv.boards[id]);
 surv.infection29=2;surv.difficulty=3;assert(g12_checkpoint("sandbox.sav",304.5,104.5,0)&&save12.version==13);g12_new(9);double x,y;int dir;assert(g12_load("sandbox.sav",&x,&y,&dir)&&surv.infection29==2&&surv.difficulty==3);
 FILE *f=fopen("sandbox.sav","r+b");assert(f);fseek(f,-1,SEEK_END);int v=fgetc(f);fseek(f,-1,SEEK_END);fputc(v^1,f);fclose(f);assert(!g12_load("sandbox.sav",&x,&y,&dir));
 puts("PASS: population levels, sight/hearing and last location, original room edges and structural doors, door barricades and removal, sandbox save v13 CRC");return 0;}
