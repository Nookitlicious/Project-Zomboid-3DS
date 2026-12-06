#ifndef PZ_COMPAT16_H
#define PZ_COMPAT16_H
/* Bridge the original local-index projects23.h to persistent global coordinates.
 * No changes to World12 chunks, texture loading or streaming scheduler. */
typedef struct {int x,y;unsigned char kind,orient;} C16Built;
typedef struct {int x,y;float growth,water;} C16Garden;
typedef struct {int nb,ng;C16Built b[BUILD_MAX];C16Garden g[GARDEN_MAX];} C16State;
static C16State compat16,compat16_load;
static int c16_cell(int x,int y){int a=x-ox,b=y-oy;return a>=0&&b>=0&&a<SIDE&&b<SIDE?b*SIDE+a:-1;}
static void c16_commit(void){if(!sim_valid)return;
 /* Preserve objects outside the current view, replace only those bound to it. */
 for(int i=0;i<compat16.nb;)if(c16_cell(compat16.b[i].x,compat16.b[i].y)>=0)compat16.b[i]=compat16.b[--compat16.nb];else i++;
 for(int i=0;i<compat16.ng;)if(c16_cell(compat16.g[i].x,compat16.g[i].y)>=0)compat16.g[i]=compat16.g[--compat16.ng];else i++;
 for(int i=0;i<surv.build_n&&compat16.nb<BUILD_MAX;i++){Built b=surv.built[i];compat16.b[compat16.nb++]=(C16Built){ox+b.cell%SIDE,oy+b.cell/SIDE,b.kind,b.orient};}
 for(int i=0;i<surv.garden_n&&compat16.ng<GARDEN_MAX;i++){Garden p=surv.garden[i];compat16.g[compat16.ng++]=(C16Garden){ox+p.cell%SIDE,oy+p.cell/SIDE,p.growth,p.water};}
}
static void c16_bind(void){surv.build_n=surv.garden_n=0;for(int i=0;i<compat16.nb;i++){C16Built b=compat16.b[i];int c=c16_cell(b.x,b.y);if(c<0)continue;surv.built[surv.build_n++]=(Built){c,b.kind,b.orient};if(b.kind!=BUILT_FLOOR)sim_grid[c]|=b.orient?BLOCK_W:BLOCK_N;}for(int i=0;i<compat16.ng;i++){C16Garden p=compat16.g[i];int c=c16_cell(p.x,p.y);if(c>=0)surv.garden[surv.garden_n++]=(Garden){c,p.growth,p.water};}}
/* Keep distant gardens advancing on the same original growth/water rules. */
static void c16_garden_tick(float dt,int rain){garden_tick(&surv,dt,rain);for(int i=0;i<compat16.ng;i++){C16Garden *p=&compat16.g[i];if(c16_cell(p->x,p->y)>=0)continue;p->water=fmaxf(0,fminf(100,p->water+dt*(rain?.5f:-.045f)));if(p->water>=25)p->growth=fminf(1,p->growth+dt/(240.f*10.f));}}
static int c16_valid(const C16State *s){if(s->nb<0||s->nb>BUILD_MAX||s->ng<0||s->ng>GARDEN_MAX)return 0;for(int i=0;i<s->nb;i++){C16Built b=s->b[i];if(b.x<0||b.y<0||b.x>=W10_MAX_COORD||b.y>=W10_MAX_COORD||b.kind<BUILT_WALL||b.kind>BUILT_FLOOR||b.orient>1)return 0;for(int j=0;j<i;j++){C16Built a=s->b[j];if(a.x==b.x&&a.y==b.y&&((a.kind==BUILT_FLOOR&&b.kind==BUILT_FLOOR)||(a.kind!=BUILT_FLOOR&&b.kind!=BUILT_FLOOR&&a.orient==b.orient)))return 0;}}for(int i=0;i<s->ng;i++){C16Garden p=s->g[i];if(p.x<0||p.y<0||p.x>=W10_MAX_COORD||p.y>=W10_MAX_COORD||!rangef(p.growth,0,1)||!rangef(p.water,0,100))return 0;for(int j=0;j<i;j++)if(s->g[j].x==p.x&&s->g[j].y==p.y)return 0;}return 1;}
static int c16_write(FILE *f){uint32_t tag=0x36314347u,crc=crc32(0,(const unsigned char*)&compat16,sizeof compat16);return c16_valid(&compat16)&&fwrite(&tag,1,4,f)==4&&fwrite(&compat16,1,sizeof compat16,f)==sizeof compat16&&fwrite(&crc,1,4,f)==4;}
static int c16_read(FILE *f,int ver){memset(&compat16_load,0,sizeof compat16_load);if(ver<3)return fgetc(f)==EOF&&!ferror(f);uint32_t tag,crc;return fread(&tag,1,4,f)==4&&tag==0x36314347u&&fread(&compat16_load,1,sizeof compat16_load,f)==sizeof compat16_load&&fread(&crc,1,4,f)==4&&(ver>=5||(fgetc(f)==EOF&&!ferror(f)))&&crc==crc32(0,(const unsigned char*)&compat16_load,sizeof compat16_load)&&c16_valid(&compat16_load);}
/* Preserve the original grass test using the original read-only archive.
 * Only called when the user explicitly opens gardening / plants, never by
 * movement, rendering, prefetch or the World10 worker. Cache one 30x30 region. */
static unsigned char c16_surface[900];static int c16_rx=-1,c16_ry=-1;
static int c16_surface_read(const char *root,int rx,int ry){if(rx<0||ry<0)return 0;if(rx==c16_rx&&ry==c16_ry)return 1;char path[256];snprintf(path,sizeof path,"%scells/%d_%d.pzr",root,rx/10,ry/10);FILE *f=fopen(path,"rb");if(!f)return 0;unsigned char tag[4],e[16];int ok=w10_read(f,0,tag,4)&&!memcmp(tag,"PZR1",4)&&w10_read(f,4+16*((rx%10)*10+ry%10),e,16);if(!ok){fclose(f);return 0;}uint32_t pos=w10_u32(e),n=w10_u32(e+4),raw=w10_u32(e+8),kind=w10_u32(e+12);if(pos<1604||!n||n>2101248||raw<36||raw>2097152||kind!=1){fclose(f);return 0;}unsigned char *zip=malloc(n),*blob=malloc((size_t)raw+1);ok=zip&&blob&&w10_read(f,pos,zip,n);fclose(f);uLongf size=raw;if(ok)ok=uncompress(blob,&size,zip,n)==Z_OK&&size==raw;free(zip);if(ok){size_t sum=36,off=36;for(int i=0;i<9;i++){uint32_t z=w10_u32(blob+4*i);if(!z||z>raw-sum){ok=0;break;}if(i<3)off+=z;sum+=z;}if(sum!=raw)ok=0;if(ok){blob[off+w10_u32(blob+12)]=0;char *p=(char*)blob+off;int side,used=0;if(sscanf(p,"PZSURF1 %d%n",&side,&used)!=1||side!=48)ok=0;p+=used;unsigned char trial[900];for(int i=0;ok&&i<2304;i++){char *end;long v=strtol(p,&end,10);if(end==p||v<0||v>3){ok=0;break;}p=end;if(i%48<30&&i/48<30)trial[i/48*30+i%48]=(unsigned char)v;}if(ok){memcpy(c16_surface,trial,900);c16_rx=rx;c16_ry=ry;}}}free(blob);return ok;}
static void c16_surface_bind(unsigned char *g){memset(g,0,CELLS);if(c16_rx<0)return;for(int y=0;y<30;y++)for(int x=0;x<30;x++){int i=c16_cell(c16_rx*30+x,c16_ry*30+y);if(i>=0)g[i]=c16_surface[y*30+x];}}
#endif
