#ifndef PZ_SURVIVAL28_STATE_H
#define PZ_SURVIVAL28_STATE_H
/* Coordinate-keyed extension, not part of the original save structs. Fixed size.
 * time is in legacy calendar units, one day = 240. No per-frame allocations. */
enum {A28_FORAGE=28,A28_FISH,A28_COLLECTOR,A28_RAINWATER,A28_BOIL,A28_GEN_PLACE,A28_GEN_REFUEL,A28_GEN_SWITCH,A28_PLANT,A28_HARVEST,A28_CLEAR};
#define S28_CAP 192
#define S28_RAIN_MAX 24u
#define S28_FUEL_MAX 240u
enum {S28_FORAGE=1,S28_FISH,S28_RAIN,S28_GENERATOR,S28_CROP};
typedef struct {int32_t x,y;uint16_t kind,value;uint32_t until;} S28Entry;
_Static_assert(sizeof(S28Entry)==16,"Survival28 save layout");
static S28Entry s28_state[S28_CAP],s28_load[S28_CAP];
static int s28_active;
static int s28_find(int x,int y,int kind,int create){int free=-1;for(int i=0;i<S28_CAP;i++){S28Entry *r=s28_state+i;if(r->kind==kind&&r->x==x&&r->y==y)return i;if(!r->kind&&free<0)free=i;}if(create&&free>=0&&x>=0&&y>=0&&x<W10_MAX_COORD&&y<W10_MAX_COORD){s28_state[free]=(S28Entry){x,y,kind,0,0};s28_active=1;return free;}return -1;}
static void s28_reset(void){memset(s28_state,0,sizeof s28_state);s28_active=0;}
static int s28_valid(const S28Entry *a){for(int i=0;i<S28_CAP;i++){const S28Entry *r=a+i;if(!r->kind){if(r->x||r->y||r->value||r->until)return 0;continue;}if(r->kind>S28_CROP||r->x<0||r->y<0||r->x>=W10_MAX_COORD||r->y>=W10_MAX_COORD)return 0;
 if((r->kind==S28_FORAGE||r->kind==S28_FISH)&&(!r->until||r->value||r->x%10||r->y%10))return 0;
 if(r->kind==S28_RAIN&&(r->value>S28_RAIN_MAX||r->until))return 0;
 if(r->kind==S28_GENERATOR&&(r->value>S28_FUEL_MAX||r->until>1||(!r->value&&r->until)))return 0;
 if(r->kind==S28_CROP&&(r->until||r->value>=ITEMS||!cat28_crop_result(r->value)))return 0;
 for(int j=0;j<i;j++)if(a[j].kind==r->kind&&a[j].x==r->x&&a[j].y==r->y)return 0;}return 1;}
static int s28_write(FILE *f){uint32_t tag=0x38325350u,crc=crc32(0,(const unsigned char*)s28_state,sizeof s28_state);return s28_valid(s28_state)&&fwrite(&tag,1,4,f)==4&&fwrite(s28_state,1,sizeof s28_state,f)==sizeof s28_state&&fwrite(&crc,1,4,f)==4;}
static int s28_read(FILE *f,int version){memset(s28_load,0,sizeof s28_load);if(version<12)return 1;uint32_t tag,crc;return fread(&tag,1,4,f)==4&&tag==0x38325350u&&fread(s28_load,1,sizeof s28_load,f)==sizeof s28_load&&fread(&crc,1,4,f)==4&&crc==crc32(0,(const unsigned char*)s28_load,sizeof s28_load)&&s28_valid(s28_load)&&(version>=13||(fgetc(f)==EOF&&!ferror(f)));}
static void s28_restore(int version){memcpy(s28_state,s28_load,sizeof s28_state);s28_active=version>=12;}
static int s28_power(double time,int x,int y){if(time<14.*240.)return 1;if(!s28_active)return 0;for(int i=0;i<S28_CAP;i++){const S28Entry *r=s28_state+i;if(r->kind==S28_GENERATOR&&r->until&&r->value&&abs(x-r->x)<=12&&abs(y-r->y)<=12)return 1;}return 0;}
static int s28_near(int x,int y,int kind){int best=-1,dist=3;for(int i=0;i<S28_CAP;i++){S28Entry *r=s28_state+i;if(r->kind!=kind)continue;int d=abs(x-r->x)+abs(y-r->y);if(d<dist){best=i;dist=d;}}return best;}
/* Called once per integer calendar-unit crossing. A maximum of 192 records,
 * no background disk access. Rain is checked for every elapsed unit. */
static void s28_calendar(double before,double now){if(!s28_active||now<=before)return;unsigned a=(unsigned)before,b=(unsigned)now;if(a==b)return;for(int i=0;i<S28_CAP;i++){S28Entry *r=s28_state+i;if(r->kind==S28_GENERATOR&&r->until){unsigned d=b-a;r->value=d>=r->value?0:r->value-d;if(!r->value)r->until=0;}else if(r->kind==S28_RAIN&&r->value<S28_RAIN_MAX){for(unsigned t=a+1;t<=b&&r->value<S28_RAIN_MAX;t++)if(t%4==0&&weather_rain((float)t))r->value++;}else if((r->kind==S28_FORAGE||r->kind==S28_FISH)&&r->until<=b)memset(r,0,sizeof *r);}}
#endif
