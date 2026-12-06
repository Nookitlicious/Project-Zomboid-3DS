#ifndef PZ_MAP11B_H
#define PZ_MAP11B_H
/* Continuous viewport over existing PZMAP1 geography. Four bounded 256px pages,
 * one read per frame, no World12 changes. All textures released on leaving Map. */
#define MAP11B_SIZE 256
#define MAP11B_BYTES (MAP11B_SIZE*MAP11B_SIZE*2u)
#define MAP11C_SLOTS 4
#define MAP11C_RESERVE (4608u*1024u)
#ifndef MAP11C_ROOT
#define MAP11C_ROOT G12_SAVE_ROOT "map11b/"
#endif
enum {MAP11B_X=4,MAP11B_Y=30,MAP11B_W=312,MAP11B_H=156};
typedef struct {C3D_Tex tex;int allocated,state,x,y,bounds[4];} Map11Page;
static Map11Page map11c_pages[MAP11C_SLOTS];
static int map11b_open,map11b_overview,map11b_valid,map11c_zoom,map11c_drag,map11c_lastx,map11c_lasty,map11c_world_valid,map11c_world[4];
static double map11c_cx,map11c_cy;
static const char *map11b_status="Map data not prepared";
static double map11c_scale(void){if(map11b_overview&&map11c_world_valid)return (double)MAP11B_H/(map11c_world[3]-map11c_world[1])*(1<<map11c_zoom);return MAP11B_W/300.0*(1<<map11c_zoom);}
static void map11c_clamp(void){double scale=map11c_scale(),hw=MAP11B_W/(2*scale),hh=MAP11B_H/(2*scale);double x0=0,y0=0,x1=W10_MAX_COORD,y1=W10_MAX_COORD;
 if(map11c_world_valid){x0=map11c_world[0];y0=map11c_world[1];x1=map11c_world[2];y1=map11c_world[3];}
 map11c_cx=x1-x0<2*hw?(x0+x1)/2:fmax(x0+hw,fmin(x1-hw,map11c_cx));map11c_cy=y1-y0<2*hh?(y0+y1)/2:fmax(y0+hh,fmin(y1-hh,map11c_cy));}
static void map11b_select(double x,double y){map11c_cx=x;map11c_cy=y;map11b_overview=0;map11c_zoom=0;map11c_clamp();}
static void map11b_close(void){for(int i=0;i<MAP11C_SLOTS;i++){if(map11c_pages[i].allocated)C3D_TexDelete(&map11c_pages[i].tex);memset(&map11c_pages[i],0,sizeof map11c_pages[i]);}map11b_valid=map11b_open=map11c_drag=map11c_world_valid=0;}
static int map11c_header(FILE *f,const W10Info *w,int x,int y,int *bounds){unsigned char h[44];int ok=fread(h,1,44,f)==44&&!memcmp(h,"PZMAP1\0\0",8)&&w10_u32(h+8)==MAP11B_SIZE&&w10_u32(h+12)==(unsigned)w->x&&w10_u32(h+16)==(unsigned)w->y&&w10_u32(h+20)==(unsigned)w->pages&&w10_u32(h+24)==w->chunks;
 for(int i=0;ok&&i<4;i++){unsigned a=w10_u32(h+28+i*4);if(a>W10_MAX_COORD)ok=0;else bounds[i]=a;}
 ok=ok&&bounds[0]<bounds[2]&&bounds[1]<bounds[3]&&bounds[2]-bounds[0]==bounds[3]-bounds[1];
 if(x>=0)ok=ok&&bounds[0]==x*300&&bounds[1]==y*300&&bounds[2]-bounds[0]==300;else ok=ok&&w->x>=bounds[0]&&w->x<bounds[2]&&w->y>=bounds[1]&&w->y<bounds[3];return ok;}
static int map11c_load(Map11Page *p,const char *path,const W10Info *w,int x,int y){p->x=x;p->y=y;p->state=-1;FILE *f=fopen(path,"rb");if(!f){map11b_status="Map section unavailable";return 0;}
 if(!map11c_header(f,w,x,y,p->bounds)){fclose(f);map11b_status="Map world/bounds mismatch";return 0;}
 if(!p->allocated){if(linearSpaceFree()<MAP11C_RESERVE+MAP11B_BYTES||!C3D_TexInit(&p->tex,256,256,GPU_RGBA4)){fclose(f);map11b_status="Not enough map texture memory";return 0;}p->allocated=1;C3D_TexSetFilter(&p->tex,GPU_LINEAR,GPU_LINEAR);}
 unsigned char crc[4];int ok=fread(p->tex.data,1,MAP11B_BYTES,f)==MAP11B_BYTES&&fread(crc,1,4,f)==4&&w10_u32(crc)==crc32(0,p->tex.data,MAP11B_BYTES)&&fgetc(f)==EOF&&!ferror(f);fclose(f);
 if(!ok){map11b_status="Map data failed integrity check";return 0;}C3D_TexFlush(&p->tex);p->state=1;return 1;}
static void map11c_range(int *x0,int *y0,int *x1,int *y1){double s=map11c_scale();*x0=(int)floor((map11c_cx-MAP11B_W/(2*s))/300);*x1=(int)floor((map11c_cx+MAP11B_W/(2*s)-.000001)/300);*y0=(int)floor((map11c_cy-MAP11B_H/(2*s))/300);*y1=(int)floor((map11c_cy+MAP11B_H/(2*s)-.000001)/300);}
static int map11c_needed(Map11Page *p,int a,int b,int c,int d){return p->state&&(map11b_overview?p->x==-1:p->x>=a&&p->x<=c&&p->y>=b&&p->y<=d);}
static void map11b_update(int opened,double px,double py,const W10Info *w){
 if(!opened){if(map11b_open)map11b_close();return;}
 if(!map11b_open){map11b_open=1;FILE *f=fopen(MAP11C_ROOT "overview.pzm","rb");if(f){map11c_world_valid=map11c_header(f,w,-1,-1,map11c_world);fclose(f);}map11b_select(px,py);}
 int a,b,c,d;map11c_range(&a,&b,&c,&d);if(map11b_overview)a=c=b=d=-1;
 map11b_valid=0;for(int i=0;i<MAP11C_SLOTS;i++)if(map11c_needed(&map11c_pages[i],a,b,c,d)&&map11c_pages[i].state==1)map11b_valid=1;
 for(int y=b;y<=d;y++)for(int x=a;x<=c;x++){if(!map11b_overview&&(x<0||y<0||x>=W10_MAX_COORD/300||y>=W10_MAX_COORD/300))continue;int found=0,slot=-1;
  for(int i=0;i<MAP11C_SLOTS;i++){Map11Page *p=&map11c_pages[i];if(p->state&&p->x==x&&p->y==y)found=1;if(!map11c_needed(p,a,b,c,d)&&(slot<0||(!map11c_pages[slot].allocated&&p->allocated)))slot=i;}
  if(found||slot<0)continue;char path[200];if(map11b_overview)snprintf(path,sizeof path,MAP11C_ROOT "overview.pzm");else snprintf(path,sizeof path,MAP11C_ROOT "%d_%d.pzm",x,y);
  if(map11c_load(&map11c_pages[slot],path,w,x,y))map11b_valid=1;return; /* max one page read per frame */
 }
}
static void map11b_touch(int x,int y,double px,double py){map11c_drag=0;
 if(y>=188&&y<210){if(x<80){if(map11b_overview)map11b_overview=0;else if(map11c_world_valid){map11b_overview=1;map11c_cx=(map11c_world[0]+map11c_world[2])*.5;map11c_cy=(map11c_world[1]+map11c_world[3])*.5;}map11c_zoom=0;}else if(x<160){if(map11c_zoom>0)map11c_zoom--;else if(!map11b_overview&&map11c_world_valid){map11b_overview=1;map11c_zoom=2;}}else if(x<240){if(map11c_zoom<2)map11c_zoom++;else if(map11b_overview){map11b_overview=0;map11c_zoom=0;}}else map11b_select(px,py);map11c_clamp();return;}
 if(x>=MAP11B_X&&x<MAP11B_X+MAP11B_W&&y>=MAP11B_Y&&y<MAP11B_Y+MAP11B_H){map11c_drag=1;map11c_lastx=x;map11c_lasty=y;}}
static void map11c_drag_update(int held,int x,int y){if(!held){map11c_drag=0;return;}if(!map11c_drag)return;double s=map11c_scale();map11c_cx-=(x-map11c_lastx)/s;map11c_cy-=(y-map11c_lasty)/s;map11c_lastx=x;map11c_lasty=y;map11c_clamp();}
static void map11b_draw(double px,double py){double s=map11c_scale(),left=map11c_cx-MAP11B_W/(2*s),top=map11c_cy-MAP11B_H/(2*s),right=left+MAP11B_W/s,bottom=top+MAP11B_H/s;
 for(int i=0;i<MAP11C_SLOTS;i++){Map11Page *p=&map11c_pages[i];if(p->state!=1||(map11b_overview!=(p->x<0)))continue;int *b=p->bounds;double x0=fmax(left,b[0]),y0=fmax(top,b[1]),x1=fmin(right,b[2]),y1=fmin(bottom,b[3]);if(x1<=x0||y1<=y0)continue;double w=b[2]-b[0],h=b[3]-b[1];
  Tex3DS_SubTexture uv={.width=256,.height=256,.left=(x0-b[0])/w,.right=(x1-b[0])/w,.top=1-(y0-b[1])/h,.bottom=1-(y1-b[1])/h};C2D_Image im={&p->tex,&uv};C2D_DrawImageAt(im,MAP11B_X+(x0-left)*s,MAP11B_Y+(y0-top)*s,.52f,NULL,(x1-x0)*s/256,(y1-y0)*s/256);}
 if(map11b_valid&&px>=left&&px<right&&py>=top&&py<bottom){float x=MAP11B_X+(px-left)*s,y=MAP11B_Y+(py-top)*s;if(x>=MAP11B_X+4&&x<MAP11B_X+MAP11B_W-4&&y>=MAP11B_Y+4&&y<MAP11B_Y+MAP11B_H-4){C2D_DrawEllipseSolid(x-4,y-4,.62f,8,8,C2D_Color32(45,35,30,255));C2D_DrawEllipseSolid(x-2.5f,y-2.5f,.65f,5,5,C2D_Color32(232,51,40,255));}}
}
#endif
