#define _POSIX_C_SOURCE 200809L
#define main mock_native_entry
#include "../source/dev10_main.c"
#undef main
#include <assert.h>
#include <unistd.h>
#include <sys/stat.h>
static void fixture(void){
 const char *text="PZFIX1 3\n9 14 0 1\n9 14 0 2\n9 14 0 3\n0 0 0 0 0\n";int n=strlen(text);unsigned char raw[1024]={0},zip[1024],head[1604]={0};uint32_t sizes[9]={1,1,1,1,1,1,n,1,1};memcpy(raw,sizes,36);memcpy(raw+42,text,n);uLongf zn=sizeof zip;assert(compress(zip,&zn,raw,44+n)==Z_OK);memcpy(head,"PZR1",4);uint32_t e[4]={1604,zn,44+n,1};memcpy(head+4+16*3,e,16);
 mkdir("sdmc:",0700);mkdir("sdmc:/3ds",0700);mkdir(OLD_ROOT,0700);mkdir(OLD_ROOT "world261/",0700);mkdir(OLD_ROOT "world261/cells/",0700);mkdir(OLD_ROOT "metadata263/",0700);
 FILE *f=fopen(OLD_ROOT "world261/cells/1_0.pzr","wb");assert(f);fwrite(head,1,sizeof head,f);fwrite(zip,1,zn,f);fclose(f);
 unsigned char mh[1204]={0},r[5]={1,0,9,14,2};memcpy(mh,"PZM3",4);uint32_t me[3]={1204,5,crc32(0,raw,44+n)};memcpy(mh+4+12*3,me,12);f=fopen(OLD_ROOT "metadata263/1_0.pzm","wb");assert(f);fwrite(mh,1,sizeof mh,f);fwrite(r,1,5,f);fclose(f);
}
int main(void){
 info=(W10Info){309,104,1,20};W10Chunk *a=chunks,*b=chunks+1;a->state=b->state=2;a->x=30;a->y=10;b->x=31;b->y=10;memset(a->links,127,sizeof a->links);memset(b->links,127,sizeof b->links);double px=309.5,py=104.5;int dir=4;
 g12_new(1010);ui_reset();a->meta[49]=3;ui_sync19(px,py);g12_visibility(px,py,dir);fixture();F1010 v;int exact=0;assert(f1010_read(OLD_ROOT "world261/",10,3,&exact)==3&&exact);assert(f1010_water(OLD_ROOT "world261/",px,py,1,&v)&&v.capacity==2&&v.x==309&&v.y==104);
 // Real fixture actions and consumption after shutoff.
 surv.nz=0;surv.time=0;assert(inv_add(&surv,RAW_EGG));unsigned egg=inv_first(&surv,RAW_EGG);assert(fixture1010b_start(px,py,F1010_STOVE));fixture1010b_tick(px,py,10,0);assert(surv.items[inv_find(&surv,egg)].kind==COOKED_EGG);
 surv.fatigue=50;assert(fixture1010b_start(px,py,F1010_BED));fixture1010b_tick(px,py,2,0);assert(asleep&&rest);asleep=rest=0;
 assert(room1010_toggle(room_approx,px,py));assert(room1010_lit[local_cell(px-ox,py-oy)]);assert(night1010(180)>.4f);assert(light1010_shade(180,1,1,0,0,0,0)<light1010_shade(180,0,1,0,0,0,0));
 surv.time=14*240;assert(!f1010_power(surv.time));assert(!fixture1010b_start(px,py,F1010_STOVE));assert(!room1010_toggle(room_approx,px,py));assert(inv_add(&surv,EMPTY_BOTTLE));unsigned bottle=inv_first(&surv,EMPTY_BOTTLE);assert(water1010_start(px,py,1,bottle));water1010_tick(px,py,3,0);assert(surv.items[inv_find(&surv,bottle)].kind==WATER&&u1010_used(309,104,0)==1);assert(u1010_take(309,104,0,2));assert(!f1010_water(OLD_ROOT "world261/",px,py,1,&v));
 assert(g12_checkpoint("utility.sav",px,py,dir));g12_new(777);assert(!u1010_used(309,104,0));assert(g12_load("utility.sav",&px,&py,&dir));assert(u1010_used(309,104,0)==2);assert(u1010_find(309,104,0,U1010_LIGHT,0)>=0);
 // Migrate exact legacy v4/v5 byte layout; verify corrupt new trailer fails.
 FILE *f=fopen("utility.sav","r+b");assert(f);G12Save h;assert(fread(&h,1,sizeof h,f)==sizeof h);assert(!fseek(f,-1,SEEK_END));int byte=fgetc(f);assert(!fseek(f,-1,SEEK_END));fputc(byte^1,f);fclose(f);assert(!g12_load("utility.sav",&px,&py,&dir));
 f=fopen("utility.sav","r+b");assert(f);h.version=CAT109_COUNT?5:4;rewind(f);assert(fwrite(&h,1,sizeof h,f)==sizeof h);uint32_t crc=crc32(crc32(0,(const unsigned char*)&h,sizeof h),(const unsigned char*)load_records,sizeof load_records);assert(!fseek(f,sizeof h+sizeof records,SEEK_SET));assert(fwrite(&crc,1,4,f)==4);assert(!fseek(f,0,SEEK_END));long end=ftell(f);fclose(f);assert(!truncate("utility.sav",end-sizeof u1010-8));assert(g12_load("utility.sav",&px,&py,&dir));assert(!u1010_used(309,104,0));
 // A new corpse creates at most one loot drop and never duplicates on commit.
 g12_sync(px,py);G12Record *r=g12_get(30,10,1);assert(r);r->present=1;r->enemy=(Enemy){.x=8.5,.y=4.5,.home_x=8.5,.home_y=4.5,.hp=2};g12_sync(px,py);int found=-1;for(int i=0;i<surv.nz;i++)if(zombie_ids[i]==r-records)found=i;assert(found>=0);int n=surv.nl;surv.z[found].hp=0;g12_commit();assert(surv.nl>=n+2&&surv.nl<=n+3);for(int i=n;i<surv.nl;i++)assert(surv.l[i].container==7);int after=surv.nl;g12_commit();assert(surv.nl==after);
 if(!access("map1010.pzm",F_OK)){assert(map1010_load("map1010.pzm",&info));float u,v;map1010_normal(450,150,&u,&v);assert(u==.5f&&v==.5f);map1010_touch(250,197,px,py);assert(map1010_zoom==2);C3D_TexDelete(&map1010_tex);map1010_ready=0;assert(hd1010_load("actors1010.pzh"));assert(hd1010_draw(0,0,CHAR_WALK,4,.3f,0,0,0,1,NULL));assert(!hd1010_draw(0,0,CHAR_RUN,4,0,0,0,0,1,NULL));for(int i=0;i<hd1010_pages;i++)C3D_TexDelete(&hd1010_tex[i]);}
 puts("PASS: original CRC-bound fixture metadata, timed cooking and bed, utility shutoff and reserves, room light state, v4/v5 migration, corrupt trailer rejection, persistent corpse drops, optional real-coordinate map and HD actor loader");return 0;
}
