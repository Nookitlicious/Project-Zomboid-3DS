#ifndef PZ_ACTOR_HD1010_H
#define PZ_ACTOR_HD1010_H
/* Optional pre-rendered, owner-supplied 128px or compact 64px actor frames. Missing clips
 * fall back to existing art. No extra world pages or allocation below 5 MiB. */
#define HD1010_PAGES 8
#define HD1010_FRAMES 128
static C3D_Tex hd1010_tex[HD1010_PAGES];
static int hd1010_pages,hd1010_n,hd1010_size=128;
typedef struct {unsigned char actor,look,state,dir,k,page,x,y;} HD1010Frame;
static HD1010Frame hd1010_frames[HD1010_FRAMES];
/* Sort just 128 byte indices once, not every visible actor every frame. */
static unsigned char hd111_order[HD1010_FRAMES];
static unsigned hd111_key(HD1010Frame a){return (((((unsigned)a.actor*8+a.look)*256+a.state)*8+a.dir)*8+a.k);}
static void hd111_index(void){for(int i=0;i<hd1010_n;i++){int j=i;unsigned key=hd111_key(hd1010_frames[i]);while(j>0&&hd111_key(hd1010_frames[hd111_order[j-1]])>key){hd111_order[j]=hd111_order[j-1];j--;}hd111_order[j]=i;}}
static int hd111_lower(unsigned key){int lo=0,hi=hd1010_n;while(lo<hi){int m=lo+(hi-lo)/2;if(hd111_key(hd1010_frames[hd111_order[m]])<key)lo=m+1;else hi=m;}return lo;}
static int hd1010_load(const char *path){
 FILE *f=fopen(path,"rb");if(!f)return 0;unsigned char h[16];int ok=fread(h,1,sizeof h,f)==sizeof h&&(!memcmp(h,"PZHD1\0\0\0",8)||!memcmp(h,"PZHD2\0\0\0",8));unsigned p=ok?w10_u32(h+8):0,n=ok?w10_u32(h+12):0;
 int compact=ok&&h[4]=='2';hd1010_size=compact?64:128;unsigned dim=hd1010_size*4,bytes=dim*dim*2;ok=ok&&p>0&&p<=(compact?HD1010_PAGES:4)&&n>0&&n<=HD1010_FRAMES&&n<=p*16&&linearSpaceFree()>=5u*1048576u+p*bytes;
 if(ok)ok=fread(hd1010_frames,sizeof(HD1010Frame),n,f)==n;
 for(unsigned i=0;ok&&i<n;i++){HD1010Frame a=hd1010_frames[i];ok=a.actor<=1&&a.look<(a.actor?4:8)&&a.state<(compact?CHAR_GUN_RELOAD+1:CHAR_STATES)&&a.dir<8&&a.k<CHAR_FRAMES&&a.page<p&&a.x<4&&a.y<4;int prev=0;for(unsigned j=0;ok&&j<i;j++){HD1010Frame b=hd1010_frames[j];if(a.page==b.page&&a.x==b.x&&a.y==b.y)ok=0;if(a.actor==b.actor&&a.look==b.look&&a.state==b.state&&a.dir==b.dir){if(a.k==b.k)ok=0;if(b.k+1==a.k)prev=1;}}if(a.k&&!prev)ok=0;}
 for(unsigned i=0;ok&&i<p;i++){if(!C3D_TexInit(&hd1010_tex[i],dim,dim,GPU_RGBA4)){ok=0;break;}hd1010_pages++;unsigned char crc[4];ok=fread(hd1010_tex[i].data,1,bytes,f)==bytes&&fread(crc,1,4,f)==4&&crc32(0,hd1010_tex[i].data,bytes)==w10_u32(crc);if(ok){C3D_TexFlush(&hd1010_tex[i]);C3D_TexSetFilter(&hd1010_tex[i],GPU_LINEAR,GPU_LINEAR);}}
 ok=ok&&fgetc(f)==EOF&&!ferror(f);fclose(f);if(!ok){for(int i=0;i<hd1010_pages;i++)C3D_TexDelete(&hd1010_tex[i]);hd1010_pages=0;return 0;}hd1010_n=n;hd111_index();return 1;
}
static int hd1010_draw(int actor,int look,int state,int dir,float phase,float x,float y,float z,float scale,const C2D_ImageTint *tint){
 if(actor<0||actor>1||look<0||look>7||state<0||state>255||dir<0||dir>7)return 0;
 unsigned key=hd111_key((HD1010Frame){.actor=actor,.look=look,.state=state,.dir=dir});int first=hd111_lower(key),n=hd111_lower(key+8)-first;
 if(!n||(state==CHAR_WALK||state==CHAR_RUN||state==CHAR_SPRINT||state==CHAR_GUN_WALK||state==CHAR_GUN_BACK)&&n<2)return 0;
 int k=char_frame_index(state,n,phase);if(k>=0&&k<n){HD1010Frame a=hd1010_frames[hd111_order[first+k]];float sz=hd1010_size,dim=4*sz,u=a.x*sz,v=a.y*sz;Tex3DS_SubTexture uv={.width=hd1010_size,.height=hd1010_size,.left=(u+.5f)/dim,.right=(u+sz-.5f)/dim,.top=1-(v+.5f)/dim,.bottom=1-(v+sz-.5f)/dim};C2D_Image im={&hd1010_tex[a.page],&uv};return C2D_DrawImageAt(im,x,y,z,tint,scale*64.f/sz,scale*64.f/sz);}
 return 0;
}
#endif
