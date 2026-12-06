#ifndef HEALTH_LAYOUT_H
#define HEALTH_LAYOUT_H
/* Front-facing anatomical diagram; patient left is viewer right. Shared hit/draw bounds. */
typedef struct {int x,y,w,h;} HealthRegion;
static HealthRegion health_regions[17]={{76,91,13,14},{10,91,13,14},{71,70,13,21},{15,70,13,21},{66,49,14,21},{20,49,14,21},{35,49,30,21},{36,70,28,15},{40,29,20,15},{44,44,12,5},{37,85,26,10},{51,95,15,18},{34,95,15,18},{52,113,14,18},{34,113,14,18},{52,131,18,8},{30,131,18,8}};
static int health_regions_valid(const HealthRegion *r){for(int i=0;i<17;i++)if(r[i].x<10||r[i].y<29||r[i].w<1||r[i].h<1||r[i].w>79||r[i].h>110||r[i].x>89-r[i].w||r[i].y>139-r[i].h)return 0;return 1;}
static int health_hit(int x,int y){int best=-1,priority=-1;for(int i=0;i<17;i++){HealthRegion r=health_regions[i];int z=i==10?100:i==7?50:i==6?30:0;if(z>priority&&x>=r.x&&x<r.x+r.w&&y>=r.y&&y<r.y+r.h){best=i;priority=z;}}return best;}
#endif
