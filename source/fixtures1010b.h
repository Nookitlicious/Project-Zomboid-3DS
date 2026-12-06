#ifndef PZ_FIXTURES1010B_H
#define PZ_FIXTURES1010B_H
/* Read only the original fixture section, on explicit interaction. No change
 * to World12 or its scheduler. PZFIX1 has water/bed/stove, not exact sprite types. */
enum {F1010_WATER=1,F1010_BED=2,F1010_STOVE=3};
typedef struct {int x,y,z,k;unsigned capacity,tainted;} F1010;
static int f1010_power(float time){return time<14.f*240.f;}
static int f1010_parse(char *p,int rx,int ry,F1010 *out,int cap){
 char tag[16];int n,used=0,count=0;if(sscanf(p,"%15s %d%n",tag,&n,&used)!=2||strcmp(tag,"PZFIX1")||n<0||n>4096)return -1;p+=used;
 for(int i=0;i<n;i++){int x,y,z,k;used=0;if(sscanf(p,"%d %d %d %d%n",&x,&y,&z,&k,&used)!=4||x<0||y<0||x>=48||y>=48||z<0||z>3||k<1||k>3)return -1;p+=used;if(x<30&&y<30){if(count>=cap)return -1;out[count++]=(F1010){rx*30+x,ry*30+y,z,k};}}
 for(int i=0;i<5;i++){int v;used=0;if(sscanf(p,"%d%n",&v,&used)!=1||v<0||v>1)return -1;p+=used;}while(*p==' '||*p=='\r'||*p=='\n'||*p=='\t')p++;return *p?-1:count;
}
/* At most four original regions per explicit search. Retain just nearby fixtures
 * in a fixed scratch buffer; never inflate during action ticks. */
static F1010 f1010_entries[4096];
/* Original optional PZM3 metadata is CRC-bound to the same source region.
 * A valid record replaces old water marks, including unknown legacy faucets. */
static int f1010_meta(const char *root,int rx,int ry,uint32_t crc,int count){
 char path[256];snprintf(path,sizeof path,"%smetadata263/%d_%d.pzm",root,rx/10,ry/10);FILE *f=fopen(path,"rb");if(!f)return -1;unsigned char tag[4],e[12];int ok=w10_read(f,0,tag,4)&&!memcmp(tag,"PZM3",4)&&w10_read(f,4+12*((rx%10)*10+ry%10),e,12);uint32_t pos=ok?w10_u32(e):0,n=ok?w10_u32(e+4):0;
 if(!ok||pos<1204||n>40960||n%5||w10_u32(e+8)!=crc){fclose(f);return -1;}
 unsigned char *data=malloc(n?n:1);ok=data&&w10_read(f,pos,data,n);fclose(f);int keep=0,water=0;
 for(int i=0;i<count;i++)keep+=f1010_entries[i].k!=F1010_WATER;
 for(unsigned i=0;ok&&i<n;i+=5){unsigned char *r=data+i;ok=r[0]>=1&&r[0]<=4&&r[1]<4&&r[2]<30&&r[3]<30&&(r[0]==1?r[4]>0:r[4]==0);water+=r[0]<=2;}
 if(!ok||keep+water>4096){free(data);return -1;}int k=0;for(int i=0;i<count;i++)if(f1010_entries[i].k!=F1010_WATER)f1010_entries[k++]=f1010_entries[i];
 for(unsigned i=0;i<n;i+=5){unsigned char *r=data+i;if(r[0]<=2)f1010_entries[k++]=(F1010){rx*30+r[2],ry*30+r[3],r[1],F1010_WATER,r[4],r[0]==2};}free(data);return k;
}
static int f1010_read(const char *root,int rx,int ry,int *exact_water){
 if(exact_water)*exact_water=0;
 if(rx<0||ry<0)return -1;char path[256];snprintf(path,sizeof path,"%scells/%d_%d.pzr",root,rx/10,ry/10);FILE *f=fopen(path,"rb");if(!f)return -1;
 unsigned char tag[4],e[16];int ok=w10_read(f,0,tag,4)&&!memcmp(tag,"PZR1",4)&&w10_read(f,4+16*((rx%10)*10+ry%10),e,16);if(!ok){fclose(f);return -1;}
 uint32_t pos=w10_u32(e),n=w10_u32(e+4),raw=w10_u32(e+8),kind=w10_u32(e+12);if(pos<1604||!n||n>2101248||raw<36||raw>2097152||kind!=1){fclose(f);return -1;}
 unsigned char *zip=malloc(n),*blob=malloc((size_t)raw+1);ok=zip&&blob&&w10_read(f,pos,zip,n);fclose(f);uLongf size=raw;if(ok)ok=uncompress(blob,&size,zip,n)==Z_OK&&size==raw;free(zip);int count=-1;
 if(ok){size_t sum=36,off=36;for(int i=0;i<9;i++){uint32_t z=w10_u32(blob+4*i);if(!z||z>raw-sum){ok=0;break;}if(i<6)off+=z;sum+=z;}if(ok&&sum==raw){uint32_t crc=crc32(0,blob,raw);blob[off+w10_u32(blob+24)]=0;count=f1010_parse((char*)blob+off,rx,ry,f1010_entries,4096);if(count>=0){char base[256];size_t len=strlen(root);if(len>=9&&len<sizeof base&&!strcmp(root+len-9,"world261/")){memcpy(base,root,len-9);base[len-9]=0;int k=f1010_meta(base,rx,ry,crc,count);if(k>=0){count=k;if(exact_water)*exact_water=1;}}}}}free(blob);return count;
}
static int f1010_reach(F1010 v,double px,double py){
 if(v.z!=surv.floor)return 0;int a=(int)px-ox,b=(int)py-oy,c=v.x-ox,d=v.y-oy;
 const unsigned char *g=level_grid(sim_grid,v.z);if(!g||a<0||b<0||a>=SIDE||b>=SIDE||c<0||d<0||c>=SIDE||d>=SIDE||g12_tile(v.x,v.y,v.z,NULL)<0||(getflag(g,a,b)&BLOCK_SOLID))return 0;
 if(a==c&&b==d)return 1;
 if(abs(a-c)==1&&abs(b-d)==1&&v.k==F1010_WATER&&gap2(px-ox,py-oy,c+.5f,d+.5f)<=2.25f)return (!(getflag(g,c,b)&BLOCK_SOLID)&&g109_edge(g,a,b,c,b)&&g109_edge(g,c,b,c,d))||(!(getflag(g,a,d)&BLOCK_SOLID)&&g109_edge(g,a,b,a,d)&&g109_edge(g,a,d,c,d));
 if(abs(a-c)+abs(b-d)!=1)return 0;
 return a!=c?!(getflag(g,a>c?a:c,b)&(BLOCK_W|DOOR_W)):!(getflag(g,a,b>d?b:d)&(BLOCK_N|DOOR_N));
}
static int f1010_near(const char *root,double px,double py,int kind,F1010 *out){int best=0;float dist=10;int x=(int)px,y=(int)py;for(int ry=(y-1)/30;ry<=(y+1)/30;ry++)for(int rx=(x-1)/30;rx<=(x+1)/30;rx++){int n=f1010_read(root,rx,ry,NULL);for(int i=0;i<n;i++){F1010 v=f1010_entries[i];if(v.k!=kind||!f1010_reach(v,px,py))continue;float d=gap2(px,py,v.x+.5f,v.y+.5f);if(d<dist){dist=d;*out=v;best=1;}}}return best;}
/* Pick exact local water metadata first. If it is absent or invalid for a
 * region, keep existing World12-marked fixtures accessible before shutoff.
 * Unknown capacities are never fabricated. Unsafe water cannot refill bottles. */
static int f1010_available(F1010 v,int refill){return v.tainted?!refill:f1010_power(surv.time)||u1010_used(v.x,v.y,v.z)<v.capacity;}
static int f1010_water(const char *root,double px,double py,int refill,F1010 *out){
 int x=(int)px,y=(int)py,best=0;float dist=100;for(int ry=(y-1)/30;ry<=(y+1)/30;ry++)for(int rx=(x-1)/30;rx<=(x+1)/30;rx++){int exact=0,n=f1010_read(root,rx,ry,&exact);
 for(int i=0;i<n;i++){F1010 v=f1010_entries[i];if(v.k!=F1010_WATER||!f1010_reach(v,px,py)||!f1010_available(v,refill))continue;float d=gap2(px,py,v.x+.5f,v.y+.5f)+(v.tainted?10:0);if(d<dist){dist=d;*out=v;best=1;}}
 if(!exact)for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){int xx=x+dx,yy=y+dy,m=0;if(xx<0||yy<0||xx/30!=rx||yy/30!=ry||g12_tile(xx,yy,surv.floor,&m)<0||!(m&2))continue;F1010 v={xx,yy,surv.floor,F1010_WATER,0,0};if(!f1010_reach(v,px,py)||!f1010_available(v,refill))continue;float d=gap2(px,py,xx+.5f,yy+.5f);if(d<dist){dist=d;*out=v;best=1;}}}
 return best;
}
#endif
