#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
int main(void){
 assert(as12_open("actors25.pzh"));appearance25_scan();assert(appearance25_mask==7&&as12_slots==8);
 for(int style=0;style<3;style++)for(int dir=0;dir<8;dir++){
  int b=appearance25_look(0,style),w=appearance25_look(8,style);assert(b==32*style&&w==b+8);
  assert(as12_frame(0,b,CHAR_WALK,dir,0)>=0);assert(as12_resolve(0,w,CHAR_RUN,dir,0)==as12_frame(0,w,CHAR_WALK,dir,0));
  assert(as12_resolve(0,w,CHAR_SPRINT,dir,0)==as12_frame(0,w,CHAR_WALK,dir,0));
  assert(as12_key(0,b,0,0,0)!=as12_key(1,0,0,0,0));
  as12_begin();assert(as12_request(0,b,CHAR_WALK,dir,0));assert(as12_draw(0,b,CHAR_WALK,dir,0,0,0,0,1,NULL));
 }
 assert(appearance25_cycle(0,1)==1&&appearance25_cycle(0,-1)==2&&appearance25_cycle(2,1)==0);
 assert(appearance25_hit(8,125)==3&&appearance25_hit(164,125)==4&&appearance25_hit(8,151)==5&&appearance25_hit(8,177)==6&&appearance25_hit(164,177)==7&&appearance25_hit(8,197)==-1);
 assert(appearance25_preset_write("look.preset",1,3,2));int g=0,o=0,s=0;assert(appearance25_preset_read("look.preset",&g,&o,&s)&&g==1&&o==3&&s==2);
 FILE *f=fopen("look.preset","r+b");assert(f);assert(!fseek(f,5,SEEK_SET));fputc(0,f);fclose(f);assert(!appearance25_preset_read("look.preset",&g,&o,&s));
 as12_close();assert(as12_open("actors12.pzh"));appearance25_scan();assert(appearance25_mask==1&&appearance25_cycle(0,1)==0&&appearance25_look(8,2)==8);as12_close();
 // Existing v7/v8 loads and new v10 save extension. Version 9 is not a recognized appearance save.
 g12_new(42);info.chunks=20;surv.female=1;surv.appearance25=0;double x,y;int dir;
 assert(g12_checkpoint("classic.sav",300.5,100.5,0)&&save12.version==7);
 surv.appearance25=2;assert(g12_checkpoint("custom.sav",300.5,100.5,0)&&save12.version==10);surv.appearance25=0;
 assert(g12_load("custom.sav",&x,&y,&dir)&&surv.appearance25==2&&surv.female==1);
 assert(g12_load("classic.sav",&x,&y,&dir)&&surv.appearance25==0);
 f=fopen("custom.sav","r+b");assert(f);assert(!fseek(f,-1,SEEK_END));int c=fgetc(f);assert(!fseek(f,-1,SEEK_END));fputc(c^1,f);fclose(f);assert(!g12_load("custom.sav",&x,&y,&dir)&&surv.appearance25==0);
 puts("PASS: three appearances, weapon fallback retains style, unchanged cache, touch hit regions, preset CRC, v7 migration, v10 persistence and CRC rejection");return 0;
}
