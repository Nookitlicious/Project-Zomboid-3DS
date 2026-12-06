#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 assert(as12_open("actor12-test.pzh")&&as12_slots==8&&as12_n==240&&as12_p==20);
 for(int dir=0;dir<8;dir++)for(int state=0;state<5;state++){int i=as12_frame(0,0,state,dir,0);assert(i>=0);assert(as12_frames[i].key==as12_key(0,0,state,(dir+4)&7,0));}
 assert(char_direction(0,-1)==0&&char_direction(1,0)==2&&char_direction(0,1)==4&&char_direction(-1,0)==6);
 as12_begin();assert(as12_request(0,0,CHAR_IDLE,4,0));assert(as12_request(0,0,CHAR_IDLE,5,0));assert(as12_budget==0);assert(!as12_request(0,0,CHAR_IDLE,0,0));
 assert(as12_draw(0,0,CHAR_IDLE,4,0,0,0,0,1,NULL));assert(!strcmp(as12_route,"ORIGINAL"));
 assert(as12_draw(0,0,CHAR_ATTACK,4,0,0,0,0,1,NULL));assert(!strcmp(as12_reason,"original alternate clip"));
 assert(!as12_draw(0,7,CHAR_WALK,4,0,0,0,0,1,NULL));assert(!strcmp(as12_route,"MARKER"));
 assert(!as12_draw(0,0,CHAR_DEATH,4,0,0,0,0,1,NULL));assert(!strcmp(as12_reason,"clip absent"));
 assert(!as12_draw(1,0,CHAR_WALK,4,0,0,0,0,1,NULL));assert(as12_zmiss==1);
 for(int d=0;d<8;d++){as12_begin();assert(as12_request(0,0,CHAR_IDLE,d,0));assert(as12_request(0,0,CHAR_RUN,d,0));}
 assert(as12_resident_count()==8);as12_close();assert(!as12_file&&!as12_slots);
 assert(as12_open("actor12-corrupt.pzh"));as12_begin();assert(!as12_request(0,0,CHAR_IDLE,4,0));assert(!as12_draw(0,0,CHAR_IDLE,4,0,0,0,0,1,NULL));assert(!strcmp(as12_reason,"page CRC/read failed"));as12_close();assert(!as12_open("actor12-invalid.pzh"));
 assert(as12_open("actor23-weapon-test.pzh"));
 assert(as12_frame(0,31,CHAR_IDLE,4,0)>=0&&as12_frame(1,7,CHAR_IDLE,4,0)>=0);
 assert(as12_key(0,31,0,0,0)!=as12_key(1,0,0,0,0));
 assert(as12_resolve(0,8,CHAR_WALK,4,0)==as12_frame(0,8,CHAR_WALK,4,0));
 assert(as12_resolve(0,8,CHAR_RUN,4,0)==as12_frame(0,8,CHAR_WALK,4,0));
 assert(as12_resolve(0,8,CHAR_SPRINT,4,0)==as12_frame(0,8,CHAR_WALK,4,0));
 assert(as12_resolve(0,8,CHAR_RUN,5,0)==as12_frame(0,0,CHAR_RUN,5,0));
 assert(as12_resolve(0,8,CHAR_DEATH,4,0)<0);
 /* Nine visible zombies use one page; a scene-visible corpse behind the
  * facing LOS must still get a distinct page on the next frame. */
 memset(&surv,0,sizeof surv);game_screen=2;ox=oy=0;surv.nz=10;
 memset(visible,0,sizeof visible);memset(actor_visible,0,sizeof actor_visible);
 for(int j=0;j<9;j++){surv.z[j]=(Enemy){.x=10,.y=10,.hp=1,.dir=4,.former=1};zombie_ids[j]=-1;}
 surv.z[9]=(Enemy){.x=12,.y=10,.hp=0,.dir=4,.former=1};zombie_ids[9]=-1;
 visible[local_cell(10,10)]=actor_visible[local_cell(10,10)]=1;visible[local_cell(12,10)]=1;
 int corpse=as12_frame(1,0,CHAR_DEATH,4,1),living=as12_frame(1,0,CHAR_IDLE,4,0);
 assert(corpse>=0&&living>=0&&as12_frames[corpse].page!=as12_frames[living].page);
 as12_prefetch(0,CHAR_IDLE,4,0,10,10);as12_prefetch(0,CHAR_IDLE,4,0,10,10);
 assert(as12_resident(as12_frames[corpse].page)>=0&&as12_resident(as12_frames[living].page)>=0);
 puts("PASS: scene-visible corpse and shared-page zombie prefetch");
 as12_close();
 puts("PASS: eight-way original direction, eight-page cache, two-load budget, original-only substitutes, markers and CRC rejection");return 0;
}
