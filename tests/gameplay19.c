#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static void fixture(int i,int x,int y){W10Chunk *c=chunks+i;c->state=2;c->x=x;c->y=y;memset(c->grid,0,sizeof c->grid);memset(c->meta,0,sizeof c->meta);memset(c->links,127,sizeof c->links);}
int main(void){
 info.chunks=20;info.pages=1;fixture(0,30,10);fixture(1,31,10);fixture(2,32,10);
 double px=309.5,py=104.5;g12_new(555);ui_reset();ui_sync19(px,py);float x=px-ox,y=py-oy;
 unsigned food=inv_first(&surv,FOOD);assert(food&&l15_drop(food,x,y,0,0,0));int n=-1;for(int i=0;i<surv.nl;i++)if(loot_ids[i]<0)n=i;assert(n>=0);int id=loot_ids[n];
 ui_container(&inv,&surv.l[n]);inv.loot=n;drag_begin(&drag,&inv,&surv,1,200,65);assert(drag.active);chunk_epoch++;ui_sync19(px,py);ui_refresh_local(px,py);assert(drag.active&&loot_ids[drag.loot]==id);drag.x=60;drag.y=65;assert(drag_finish(&drag,&inv,&queue,&surv,sim_grid,x,y));assert(queue.type==Q_TAKE);
 chunk_epoch++;ui_sync19(px,py);ui_refresh_local(px,py);assert(queue.type==Q_TAKE&&loot_ids[queue.target]==id);q_tick(&queue,&surv,sim_grid,sim_base[0],x,y,2,0,0);assert(!queue.type&&surv.bag[FOOD]);
 assert(inv_add(&surv,PACK));equip_pack(&surv);assert(surv.pack);inv.storage=0;inv.selected=inv_first(&surv,FOOD);drag_begin(&drag,&inv,&surv,0,50,60);assert(drag.active);chunk_epoch++;ui_sync19(px,py);ui_refresh_local(px,py);assert(drag.active);drag.x=110;drag.y=35;assert(drag_finish(&drag,&inv,&queue,&surv,sim_grid,x,y));q_tick(&queue,&surv,sim_grid,sim_base[0],x,y,2,0,0);assert(surv.items[inv_find(&surv,inv.selected)].in_pack);
 // A stair crosses the microchunk edge; original timed transition must survive refresh.
 chunks[0].links[4*49]=1;chunks[0].links[4*49+1]=0;chunks[1].links[4*(100+40)+2]=-1;chunks[1].links[4*(100+40)+3]=0;
 ui_sync19(px,py);x=px-ox;y=py-oy;assert(stairs_start(&queue,&surv,sim_grid,x,y));assert(queue.target==1);float vx,vy,vz;assert(!stairs_tick(&queue,&surv,sim_grid,&x,&y,.5f,0));stairs_visual(&queue,surv.floor,x,y,&vx,&vy,&vz);assert(vx>x&&vz>0&&vz<1);chunk_epoch++;ui_sync19(px,py);assert(queue.type==Q_STAIRS);assert(stairs_tick(&queue,&surv,sim_grid,&x,&y,2,0));assert(surv.floor==1&&ox+x==310.5&&oy+y==104.5);
 // Old movement rules remain in the original helpers.
 assert(stance_speed(0,0,0,0,0,100)==2.5f);assert(stance_speed(0,1,0,0,0,100)==6.1f);
 // Original board pressure: four seconds, with no damage before the threshold.
 surv.floor=0;surv.nz=1;surv.z[0]=(Enemy){.x=23.7f,.y=24.5f,.hp=2};memset(sim_grid,0,sizeof sim_grid);int edge=(24*SIDE+24)*2+1;sim_grid[24*SIDE+24]=BLOCK_W;surv.boards[edge]=2;pressure_reset(&pressure19);assert(!pressure_tick(&pressure19,&surv,sim_grid,24.5f,24.5f,3));assert(surv.boards[edge]==2);assert(pressure_tick(&pressure19,&surv,sim_grid,24.5f,24.5f,1));assert(surv.boards[edge]==1);l15_commit_edge(edge);int slot=l15_local_edge(edge,0);assert(slot>=0&&legacy15.edge[slot].boards==1);
 // Audio worker lifecycle using mock DSP and a tiny original-format PCM file.
 audio_ready=1;snprintf(audio_root,sizeof audio_root,"./");for(int i=0;i<2;i++)for(int j=0;j<3;j++)audio_streams[i].data[j]=malloc(STREAM_BYTES);FILE *f=fopen("menu.pcm","wb");assert(f);for(int i=0;i<100;i++)fputc(0,f);fclose(f);audio19_start();assert(audio19_thread);svcSleepThread(120000000LL);audio19_stop();assert(!audio19_thread&&music_scene==0&&audio_streams[0].active);audio_free();remove("menu.pcm");
 puts("PASS: drag and queued loot transfer survive refresh, stable backpack drag, timed cross-chunk stairs and interpolated rise, original stance helpers, barricade damage persistence, mock audio worker start/stop");return 0;
}
