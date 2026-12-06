#define _POSIX_C_SOURCE 200809L
#define WROOT "world10/"
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
static void pump(double x,double y){poll_job();upload_step();collect(x,y,w10_zoom(mode));schedule(x,y,1,0);struct timespec t={0,1000000};nanosleep(&t,NULL);}
int main(void){assert(w10_info(WROOT,&info));page_slots=2;for(int i=0;i<page_slots;i++)assert(C3D_TexInit(&pages[i].tex,512,512,GPU_RGBA4));LightEvent_Init(&wake,RESET_ONESHOT);worker=threadCreate(worker_fn,NULL,65536,0x32,0,false);assert(worker);
 for(int i=0;i<1000;i++){pump(299.8,1.5);if(w10_flag(chunks,W10_CHUNKS,300,1)>=0&&loaded_pages&&missing_pages==0)break;}
 assert(w10_flag(chunks,W10_CHUNKS,299,1)>=0&&w10_flag(chunks,W10_CHUNKS,300,1)>=0&&loaded_pages==1&&missing_pages==0);
 double x=299.8,y=1.5;unsigned wait=0;assert(!w10_move_ex(chunks,W10_CHUNKS,&x,&y,.6f,0,&wait)&&!wait&&x>300);unsigned before=loaded_pages;for(int i=0;i<100;i++)pump(x,y);assert(loaded_pages==before);
 assert(draw_n>0);for(unsigned i=1;i<draw_n;i++)assert(draw_list[i-1].key<=draw_list[i].key);mode=2;for(int i=0;i<30;i++)pump(x,y);assert(worker_errors==0);__atomic_store_n(&stop_worker,1,__ATOMIC_RELEASE);LightEvent_Signal(&wake);threadJoin(worker,UINT64_MAX);threadFree(worker);for(int i=0;i<page_slots;i++)C3D_TexDelete(&pages[i].tex);puts("PASS: persistent worker, staged GPU upload (mock), shared page retained on crossing, ordered render list");return 0;}
