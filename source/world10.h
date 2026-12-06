#ifndef PZ_WORLD10_H
#define PZ_WORLD10_H
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <zlib.h>
#define W10_SIDE 10
#define W10_ROWS 8192
#define W10_RECORD 18
#define W10_RAW (2404+W10_ROWS*W10_RECORD)
#define W10_Z (W10_RAW+1024)
#define W10_PAGE_BYTES (512u*512u*2u)
#define W10_CHUNKS 49
#define W10_MAX_PAGES 20
#define W10_SOLID 4
#define W10_NORTH (1|8)
#define W10_WEST (2|16)
#define W10_MAX_COORD 3000000
/* World10 has no active map or transition callback. Cache identity is a
 * global 10x10 chunk key; absent chunks are never interpreted as walkable. */
typedef struct {uint8_t x,y,flags,door;uint16_t page,u,v,w,h;int16_t dx,dy;} W10Tile;
typedef struct {int x,y,state;unsigned n;uint8_t grid[400],meta[400];int8_t links[1600];uint8_t fences[25],tall_fences[25],room_edges[200];W10Tile tiles[W10_ROWS];} W10Chunk;
typedef struct {int x,y,pages;unsigned chunks;} W10Info;
typedef struct {unsigned char raw[W10_RAW],compressed[W10_Z];uint64_t arena[8192];size_t used;} W10Scratch;
static voidpf w10_zalloc(voidpf opaque,uInt items,uInt size){W10Scratch *s=opaque;if(size&&items>SIZE_MAX/size)return Z_NULL;size_t n=(size_t)items*size;if(n>sizeof s->arena-s->used)return Z_NULL;size_t aligned=(n+7u)&~(size_t)7;if(aligned>sizeof s->arena-s->used)return Z_NULL;unsigned char *p=(unsigned char*)s->arena+s->used;s->used+=aligned;memset(p,0,n);return p;}
static void w10_zfree(voidpf opaque,voidpf ptr){(void)opaque;(void)ptr;}
static uint16_t w10_u16(const unsigned char *p){return (uint16_t)(p[0]|p[1]<<8);}
static uint32_t w10_u32(const unsigned char *p){return (uint32_t)p[0]|(uint32_t)p[1]<<8|(uint32_t)p[2]<<16|(uint32_t)p[3]<<24;}
static int w10_read(FILE *f,uint32_t pos,void *out,size_t n){return f&&pos<=0x7fffffffu&&n<=0x7fffffffu-pos&&!fseek(f,(long)pos,SEEK_SET)&&fread(out,1,n,f)==n;}
static int w10_info(const char *root,W10Info *i){char path[256],tag[8],extra;int ver;snprintf(path,sizeof path,"%scomplete.txt",root);FILE *f=fopen(path,"r");if(!f)return 0;int ok=fscanf(f,"%7s%d%d%d%d%u %c",tag,&ver,&i->pages,&i->x,&i->y,&i->chunks,&extra)==6&&!strcmp(tag,"PZ12")&&ver==2&&i->pages>0&&i->pages<65535&&i->x>=0&&i->x<W10_MAX_COORD&&i->y>=0&&i->y<W10_MAX_COORD&&i->chunks;fclose(f);return ok;}
static int w10_decode(W10Chunk *c,const unsigned char *raw,size_t size,int pages){
 if(size<2404)return 0;uint32_t n=w10_u32(raw);if(n>W10_ROWS||size!=2404+(size_t)n*W10_RECORD)return 0;
 for(unsigned i=0;i<400;i++)if(raw[4+i]>31)return 0;
 int last=-1;
 for(unsigned i=0;i<n;i++){const unsigned char *p=raw+2404+i*W10_RECORD;W10Tile *t=c->tiles+i;
  *t=(W10Tile){p[0],p[1],p[2],p[3],w10_u16(p+4),w10_u16(p+6),w10_u16(p+8),w10_u16(p+10),w10_u16(p+12),(int16_t)w10_u16(p+14),(int16_t)w10_u16(p+16)};
  if(t->x>=10||t->y>=10||t->flags>63||t->page>=pages||!t->w||!t->h||t->u+t->w>512||t->v+t->h>512||abs(t->dx)>4096||abs(t->dy)>4096)return 0;
  int key=(t->flags>>4)*512+(!(t->flags&1))*256+(t->x+t->y)*10+t->x;if(key<last)return 0;last=key;
 }
 memset(c->fences,0,sizeof c->fences);memset(c->tall_fences,0,sizeof c->tall_fences);memset(c->room_edges,0,sizeof c->room_edges);c->n=n;memcpy(c->grid,raw+4,400);memcpy(c->meta,raw+404,400);memcpy(c->links,raw+804,1600);return 1;
}
/* Optional fence sidecar. Read on the loader thread only, bound to the
 * World12 raw chunk CRC. Corrupt/missing entries fail closed. */
static void w15_fences(const char *root,int x,int y,uint32_t crc,W10Chunk *c){
 memset(c->fences,0,sizeof c->fences);char path[256];snprintf(path,sizeof path,"%sfences1015/%d_%d.pzf",root,x/30,y/30);FILE *f=fopen(path,"rb");if(!f)return;unsigned char h[4],b[33];int ok=w10_read(f,0,h,4)&&!memcmp(h,"PZF5",4)&&w10_read(f,4+33*((x%30)*30+y%30),b,sizeof b);fclose(f);if(!ok||w10_u32(b)!=crc||w10_u32(b+4)!=crc32(0,b+8,25))return;
 for(int k=0;k<200;k++)if(b[8+k/8]&(1u<<(k%8))){int o=k%2,v=c->grid[k/2];if(!(v&4)&&(v&(1<<o))&&!(v&(8<<o)))c->fences[k/8]|=1u<<(k%8);}
}
/* Explicit Build41 tall-hoppable edges, from local lotpack and tile definitions. */
static void w30b_fences(const char *root,int x,int y,uint32_t crc,W10Chunk *c){
 memset(c->tall_fences,0,sizeof c->tall_fences);char path[256];snprintf(path,sizeof path,"%sfences30b/%d_%d.pzf",root,x/30,y/30);FILE *f=fopen(path,"rb");if(!f)return;unsigned char h[4],b[33];int ok=w10_read(f,0,h,4)&&!memcmp(h,"PZFT",4)&&w10_read(f,4+33*((x%30)*30+y%30),b,sizeof b);fclose(f);if(!ok||w10_u32(b)!=crc||w10_u32(b+4)!=crc32(0,b+8,25))return;
 for(int k=0;k<200;k++)if(b[8+k/8]&(1u<<(k%8))){int o=k%2,v=c->grid[k/2];if(!(v&4)&&(v&(1<<o))&&!(v&(8<<o))&&!(c->meta[k/2]&(32<<o)))c->tall_fences[k/8]|=1u<<(k%8);}
}
/* Original room boundary sidecar: 2 bits per N/W edge (unknown/same/different).
 * Optional and CRC-bound to the immutable world chunk. No main-thread reads. */
static void w111r_rooms(const char *root,int x,int y,uint32_t crc,W10Chunk *c){
 char path[256];unsigned char h[4],b[208];snprintf(path,sizeof path,"%srooms111r/%d_%d.pzr",root,x/30,y/30);FILE *f=fopen(path,"rb");if(!f)return;
 int ok=w10_read(f,0,h,4)&&!memcmp(h,"PZR6",4)&&w10_read(f,4+208*((x%30)*30+y%30),b,sizeof b);fclose(f);
 if(ok&&w10_u32(b)==crc&&w10_u32(b+4)==crc32(0,b+8,200))memcpy(c->room_edges,b+8,200);
}
/* Called on loader thread only. Return 1 ready, 0 absent, -1 invalid/IO error. */
static int w10_read_chunk(const char *root,int x,int y,int pages,W10Chunk *out,W10Scratch *s){
 if(x<0||y<0||x>=W10_MAX_COORD/10||y>=W10_MAX_COORD/10)return 0;
 char path[256];snprintf(path,sizeof path,"%scells/%d_%d.pz10",root,x/30,y/30);FILE *f=fopen(path,"rb");if(!f)return 0;unsigned char tag[4],entry[16];int ok=w10_read(f,0,tag,4)&&!memcmp(tag,"PZ12",4)&&w10_read(f,4+16*((x%30)*30+y%30),entry,16);if(!ok){fclose(f);return -1;}
 uint32_t pos=w10_u32(entry),n=w10_u32(entry+4),raw=w10_u32(entry+8),crc=w10_u32(entry+12);
 if(!pos&&!n&&!raw&&!crc){fclose(f);return 0;}
 if(pos<14404||!n||n>W10_Z||raw<2404||raw>W10_RAW||!w10_read(f,pos,s->compressed,n)){fclose(f);return -1;}fclose(f);
 s->used=0;z_stream z={0};z.zalloc=w10_zalloc;z.zfree=w10_zfree;z.opaque=s;if(inflateInit(&z)!=Z_OK)return -1;z.next_in=s->compressed;z.avail_in=n;z.next_out=s->raw;z.avail_out=raw;int result=inflate(&z,Z_FINISH);ok=result==Z_STREAM_END&&z.total_out==raw&&z.total_in==n;inflateEnd(&z);if(!ok||crc32(0,s->raw,raw)!=crc||!w10_decode(out,s->raw,raw,pages))return -1;
 w15_fences(root,x,y,crc,out);w30b_fences(root,x,y,crc,out);w111r_rooms(root,x,y,crc,out);return 1;
}
static int w10_read_page(const char *root,int page,unsigned char *pixels){char path[256];snprintf(path,sizeof path,"%spages/%05d.pzt",root,page);FILE *f=fopen(path,"rb");if(!f)return 0;unsigned char h[12];int ok=fread(h,1,12,f)==12&&!memcmp(h,"PZT0",4)&&w10_u32(h+4)==W10_PAGE_BYTES&&fread(pixels,1,W10_PAGE_BYTES,f)==W10_PAGE_BYTES&&fgetc(f)==EOF&&!ferror(f)&&crc32(0,pixels,W10_PAGE_BYTES)==w10_u32(h+8);fclose(f);return ok;}
static W10Chunk *w10_find(W10Chunk *cache,int n,int x,int y){for(int i=0;i<n;i++)if(cache[i].state&&cache[i].x==x&&cache[i].y==y)return cache+i;return NULL;}
static int w10_flag(W10Chunk *cache,int n,int x,int y){if(x<0||y<0||x>=W10_MAX_COORD||y>=W10_MAX_COORD)return -1;W10Chunk *c=w10_find(cache,n,x/10,y/10);return c&&c->state==2?c->grid[(y%10)*10+x%10]:-1;}
static int w10_ring(int x,int y){return abs(x)>abs(y)?abs(x):abs(y);}
static int w10_step(W10Chunk *cache,int n,double x,double y,double nx,double ny){
 if(!isfinite(x)||!isfinite(y)||!isfinite(nx)||!isfinite(ny)||x<0||y<0||nx<0||ny<0||x>=W10_MAX_COORD||y>=W10_MAX_COORD||nx>=W10_MAX_COORD||ny>=W10_MAX_COORD)return 0;
 int a=(int)x,b=(int)y,c=(int)nx,d=(int)ny;if(abs(a-c)+abs(b-d)>1)return 0;
 int old=w10_flag(cache,n,a,b),next=w10_flag(cache,n,c,d);if(old<0||next<0||(old&W10_SOLID)||(next&W10_SOLID))return 0;
 if(a!=c&&((a>c?old:next)&W10_WEST))return 0;if(b!=d&&((b>d?old:next)&W10_NORTH))return 0;return 1;
}
static unsigned w10_move_ex(W10Chunk *cache,int n,double *x,double *y,float dx,float dy,unsigned *wait){if(!isfinite(dx)||!isfinite(dy)||fabsf(dx)>4||fabsf(dy)>4)return 0;int steps=(int)ceilf(fmaxf(fabsf(dx),fabsf(dy))*16);if(!steps)return 0;double a=dx/(double)steps,b=dy/(double)steps;unsigned blocked=0;for(int i=0;i<steps;i++){if(a){if(w10_step(cache,n,*x,*y,*x+a,*y))*x+=a;else{if(wait&&w10_flag(cache,n,(int)(*x+a),(int)*y)<0)*wait=1;blocked|=1;a=0;}}if(b){if(w10_step(cache,n,*x,*y,*x,*y+b))*y+=b;else{if(wait&&w10_flag(cache,n,(int)*x,(int)(*y+b))<0)*wait=1;blocked|=2;b=0;}}}return blocked;}
static unsigned w10_move(W10Chunk *cache,int n,double *x,double *y,float dx,float dy){return w10_move_ex(cache,n,x,y,dx,dy,NULL);}
/* Distance presets bound actual tile selection, separate from cache radius. */
static int w10_radius(int mode){return mode==0?9:mode==1?13:17;}
static float w10_zoom(int mode){return mode==0?1.f:mode==1?.75f:.55f;}
static int w10_tile_visible(int mode,double px,double py,int x,int y){return fabs(x+.5-px)<=w10_radius(mode)&&fabs(y+.5-py)<=w10_radius(mode);}
static float w10_chunk_score(int x,int y,double px,double py,float vx,float vy){float dx=(float)(x*10+5-px),dy=(float)(y*10+5-py);return dx*dx+dy*dy-16.f*(dx*vx+dy*vy);}
#endif
