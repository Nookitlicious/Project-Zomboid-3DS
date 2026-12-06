#ifndef PZ_SPAWN1010_H
#define PZ_SPAWN1010_H
/* Optional, read-only spawn point table exported from installed Build 41.
 * Coordinates are validated against the existing packed world on PC.
 * No runtime archive work or changes to the streaming scheduler. */
#define SPAWN1010_TOWNS 4
#define SPAWN1010_MAX 32
static const char *const spawn1010_names[]={"Random indoor start","Rosewood","Riverside","Muldraugh","West Point"};
static struct {int x,y;} spawn1010_points[SPAWN1010_TOWNS][SPAWN1010_MAX];
static unsigned spawn1010_count[SPAWN1010_TOWNS];
static int spawn1010_town;
static int spawn1010_read(const char *path,const W10Info *w){
 memset(spawn1010_count,0,sizeof spawn1010_count);FILE *f=fopen(path,"r");if(!f)return 0;
 char tag[16];int x,y,p,t,n=0;unsigned chunks;
 int ok=fscanf(f,"%15s%d%d%d%u",tag,&x,&y,&p,&chunks)==5&&!strcmp(tag,"PZSPAWN1")&&x==w->x&&y==w->y&&p==w->pages&&chunks==w->chunks;
 while(ok){int rc=fscanf(f,"%d%d%d",&t,&x,&y);if(rc==EOF){ok=!ferror(f);break;}if(rc!=3||t<0||t>=SPAWN1010_TOWNS||x<0||y<0||x>=W10_MAX_COORD||y>=W10_MAX_COORD||spawn1010_count[t]>=SPAWN1010_MAX){ok=0;break;}unsigned i=spawn1010_count[t]++;spawn1010_points[t][i].x=x;spawn1010_points[t][i].y=y;n++;}
 fclose(f);if(!ok){memset(spawn1010_count,0,sizeof spawn1010_count);return 0;}return n;
}
static int spawn1010_available(int town){if(town==0){for(int i=0;i<SPAWN1010_TOWNS;i++)if(spawn1010_count[i])return 1;return 0;}return town>0&&town<=SPAWN1010_TOWNS&&spawn1010_count[town-1];}
/* Map preview marker only; never used to start a game. */
static int spawn1010_pick(int town,unsigned seed,const W10Info *w,double *x,double *y){(void)w;if(!spawn1010_available(town))return 0;if(!town){for(int t=1;t<=SPAWN1010_TOWNS;t++)if(spawn1010_available(t)){town=t;break;}}int t=town-1;unsigned i=seed%spawn1010_count[t];*x=spawn1010_points[t][i].x+.5;*y=spawn1010_points[t][i].y+.5;return 1;}
/* Revalidate candidates against CRC-checked packed world before creating a survivor.
 * Called only from character creation, never during world traversal. */
static int spawn112_tile(const W10Chunk *c,int x,int y){int a=(y%10)*10+x%10;if((c->grid[a]&W10_SOLID)||!(c->meta[a]&1)||((c->meta[a]>>2)&7))return 0;for(unsigned i=0;i<c->n;i++){const W10Tile *t=c->tiles+i;if(t->x==x%10&&t->y==y%10&&(t->flags&1)&&!(t->flags>>4))return 1;}return 0;}
static int spawn112_pick(const char *root,int town,unsigned seed,const W10Info *w,double *x,double *y){
 if(!spawn1010_available(town))return 0;
 W10Chunk *c=malloc(sizeof *c);W10Scratch *s=malloc(sizeof *s);if(!c||!s){free(c);free(s);return 0;}
 unsigned count=0;int ts[SPAWN1010_TOWNS*SPAWN1010_MAX],is[SPAWN1010_TOWNS*SPAWN1010_MAX];
 for(int t=0;t<SPAWN1010_TOWNS;t++)if(!town||town==t+1)for(unsigned i=0;i<spawn1010_count[t];i++){ts[count]=t;is[count++]=i;}
 seed^=seed>>16;seed*=0x7feb352du;seed^=seed>>15;
 int ok=0;for(unsigned n=0;n<count;n++){unsigned j=(seed%count+n)%count;int a=spawn1010_points[ts[j]][is[j]].x,b=spawn1010_points[ts[j]][is[j]].y;if(w10_read_chunk(root,a/10,b/10,w->pages,c,s)==1&&spawn112_tile(c,a,b)){*x=a+.5;*y=b+.5;ok=1;break;}}
 free(c);free(s);return ok;
}
#endif
