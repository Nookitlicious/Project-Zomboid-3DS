#ifndef PZ_UTILITY1010B_H
#define PZ_UTILITY1010B_H
/* Small save extension: coordinate-keyed water consumption and lit room anchors.
 * No modifications to World12, G12Record, Enemy, Loot or SaveData layouts. */
#define U1010_CAP 1024
#define U1010_WATER 1
#define U1010_LIGHT 2
typedef struct {int32_t x,y;uint8_t floor,kind;uint16_t value;} U1010;
static U1010 u1010[U1010_CAP],u1010_load[U1010_CAP];
static int u1010_find(int x,int y,int floor,int kind,int create){
 int free_slot=-1;for(int i=0;i<U1010_CAP;i++){U1010 *u=u1010+i;if(!u->kind){if(free_slot<0)free_slot=i;}else if(u->x==x&&u->y==y&&u->floor==floor&&u->kind==kind)return i;}
 if(create&&free_slot>=0){u1010[free_slot]=(U1010){x,y,floor,kind,0};return free_slot;}return -1;
}
static unsigned u1010_used(int x,int y,int floor){int i=u1010_find(x,y,floor,U1010_WATER,0);return i<0?0:u1010[i].value;}
static int u1010_take_n(int x,int y,int floor,unsigned capacity,unsigned n){unsigned used=u1010_used(x,y,floor);if(!n||capacity>255||used>capacity||n>capacity-used)return 0;int i=u1010_find(x,y,floor,U1010_WATER,1);if(i<0)return 0;u1010[i].value+=n;return 1;}
static int u1010_take(int x,int y,int floor,unsigned capacity){return u1010_take_n(x,y,floor,capacity,1);}
static int u1010_valid(const U1010 *data){for(int i=0;i<U1010_CAP;i++){const U1010 *u=data+i;if(!u->kind)continue;if(u->kind>U1010_LIGHT||u->floor>3||u->x<0||u->y<0||u->x>=W10_MAX_COORD||u->y>=W10_MAX_COORD||!u->value||(u->kind==U1010_WATER?u->value>255:u->value!=1))return 0;for(int j=0;j<i;j++){const U1010 *v=data+j;if(v->kind==u->kind&&v->floor==u->floor&&v->x==u->x&&v->y==u->y)return 0;}}return 1;}
static int u1010_write(FILE *f){uint32_t tag=0x30315547,crc=crc32(0,(const unsigned char*)u1010,sizeof u1010);return u1010_valid(u1010)&&fwrite(&tag,1,4,f)==4&&fwrite(u1010,1,sizeof u1010,f)==sizeof u1010&&fwrite(&crc,1,4,f)==4;}
static int u1010_read(FILE *f,int ver){memset(u1010_load,0,sizeof u1010_load);if(ver<6)return 1;uint32_t tag,crc;return fread(&tag,1,4,f)==4&&tag==0x30315547&&fread(u1010_load,1,sizeof u1010_load,f)==sizeof u1010_load&&fread(&crc,1,4,f)==4&&crc==crc32(0,(const unsigned char*)u1010_load,sizeof u1010_load)&&u1010_valid(u1010_load)&&(ver>=8||(fgetc(f)==EOF&&!ferror(f)));}
#endif
