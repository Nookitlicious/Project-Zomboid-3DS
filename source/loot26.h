#ifndef PZ_LOOT26_H
#define PZ_LOOT26_H
/* Per-container persistent loot. Original generated items no longer occupy
 * the player-drop/corpse overlay. No texture or world format changes. */
#define LOOT26_CAP 8192u
#define LOOT26_SLOTS 4u
#define LOOT26_ID_BASE G12_CAP
#define LOOT26_ID_STRIDE 5u
#define LOOT26_TAG 0x3632544cu
#define LOOT26_CHUNK_BYTES (G12_CAP/8)
typedef struct {uint32_t key;uint16_t kind[4];uint8_t count,taken;uint16_t reserved;float age[4];} Loot26Entry;
_Static_assert(sizeof(Loot26Entry)==32,"Loot26 save layout");
static Loot26Entry loot26[LOOT26_CAP],loot26_load[LOOT26_CAP];
static uint8_t loot26_chunks[LOOT26_CHUNK_BYTES],loot26_chunks_load[LOOT26_CHUNK_BYTES];
static unsigned loot26_count,loot26_active,loot26_count_load;
static int loot26_last_x=-1,loot26_last_y=-1,loot26_last_z=-1,loot26_last_mask=-1;
static void loot26_invalidate(void){loot26_last_x=loot26_last_y=loot26_last_z=loot26_last_mask=-1;}
static void loot26_reset(void){memset(loot26,0,sizeof loot26);memset(loot26_chunks,0,sizeof loot26_chunks);loot26_count=loot26_active=0;loot26_invalidate();}
static int loot26_chunk_new(unsigned id){return id<G12_CAP&&(loot26_chunks[id/8]&(1u<<(id%8)));}
static void loot26_mark_chunk(unsigned id){loot26_chunks[id/8]|=1u<<(id%8);loot26_active=1;}
static unsigned loot26_mix(unsigned x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;return x^(x>>16);}
static int loot26_find(const Loot26Entry *table,unsigned key){unsigned p=loot26_mix(key)&(LOOT26_CAP-1);for(unsigned n=0;n<LOOT26_CAP;n++,p=(p+1)&(LOOT26_CAP-1)){if(!table[p].key||table[p].key==key)return (int)p;}return -1;}
static int loot26_rolls(unsigned *rng,int rarity){unsigned r=loot26_mix(g12_rand(rng))%100;switch(rarity){case 0:return r<35?0:r<90?1:2;case 2:return r<10?0:r<35?2:r<75?3:4;default:return r<15?0:r<48?1:r<86?2:3;}}
/* Infer room use only when nearby original furniture corroborates it. Bound
 * the scan to a 7x7 room neighborhood; never cross structural walls/doors.
 * Run once per NEW container, not per frame or world chunk. */
static int room29_profile(int x,int y,int z,int kind){
 if(z<0||z>3||x<0||y<0||x>=SIDE||y>=SIDE||!(sim_meta[z][y*SIDE+x]&1))return ROOM29_NONE;
 int counts[7]={0},q[49],head=0,tail=0;uint8_t seen[49]={0},edges[49]={0};
 for(int i=0;i<W10_CHUNKS;i++){const W10Chunk *ch=chunks+i;if(ch->state!=2)continue;int a=ch->x*10-ox-x,b=ch->y*10-oy-y;if(a>3||a+9< -3||b>3||b+9< -3)continue;for(int v=0;v<10;v++)for(int u=0;u<10;u++){int dx=a+u,dy=b+v;if(abs(dx)>3||abs(dy)>3)continue;int j=z*100+v*10+u;edges[(dy+3)*7+dx+3]=(ch->room_edges[j/2]>>((j%2)*4))&15;}}q[tail++]=y*SIDE+x;seen[24]=1;
 while(head<tail){int c=q[head++],a=c%SIDE,b=c/SIDE,k=(sim_meta[z][c]>>2)&7;if(k>=1&&k<=6)counts[k]++;
 for(int d=0;d<4;d++){int u=a+sx4[d],v=b+sy4[d],dx=u-x,dy=v-y;if(u<0||v<0||u>=SIDE||v>=SIDE||abs(dx)>3||abs(dy)>3)continue;int j=(dy+3)*7+dx+3,n=v*SIDE+u;if(seen[j]||!(sim_meta[z][n]&1))continue;int edge=u!=a?(u>a?n:c):(v>b?n:c),mask=u!=a?(BLOCK_W|DOOR_W):(BLOCK_N|DOOR_N);int ex=edge%SIDE-x,ey=edge/SIDE-y,relation=(edges[(ey+3)*7+ex+3]>>((u!=a)*2))&3;if(relation==2||(sim_base[z][edge]&mask))continue;seen[j]=1;q[tail++]=n;}}
 if(kind==1||kind==4)return ROOM29_KITCHEN;
 if(kind==3)return ROOM29_BEDROOM;
 if(kind==2&&counts[2]&&counts[1]+counts[4]+counts[5]==0)return ROOM29_BATH;
 if(kind==5)return ROOM29_WORKSHOP;
 if(kind==6){int score[5]={0,counts[1]+counts[4],counts[3],counts[2],counts[5]},best=0;for(int i=1;i<5;i++)if(score[i]>score[best])best=i;if(!best)return 0;for(int i=1;i<5;i++)if(i!=best&&score[i]==score[best])return 0;return best;}
 return 0;
}
static int loot29_item(unsigned *rng,int kind,int profile){/* Rare items and original generic staples remain reachable. */
 if(profile&&cat29_ready()&&(g12_rand(rng)>>16)%4!=0){int k=cat29_pick(profile,kind,g12_rand(rng));if(k>=0)return k;}return l15_weighted_loot(rng,kind);
}
static int loot26_generate(unsigned id,unsigned tile,int kind){unsigned key=id*400u+tile+1;int p=loot26_find(loot26,key);if(p<0)return -1;Loot26Entry *e=loot26+p;if(e->key)return p;if(loot26_count>=LOOT26_CAP*3/4)return -1;unsigned rng=loot26_mix(game_seed^((unsigned)records[id].x*0x9e3779b1u)^((unsigned)records[id].y*0x85ebca6bu)^((tile+1)*0xc2b2ae35u));int n=loot26_rolls(&rng,surv.loot_rarity);int profile=room29_profile(records[id].x*10+(tile%100)%10-ox,records[id].y*10+(tile%100)/10-oy,tile/100,kind);Loot26Entry next={.key=key};for(int i=0;i<n;i++){int item=loot29_item(&rng,kind,profile);if(item<0||item>=ITEMS)continue;next.kind[next.count++]=(uint16_t)item;}*e=next;loot26_count++;return p;}
static void loot26_commit_row(int id,const Loot *l){unsigned n=(unsigned)(id-LOOT26_ID_BASE),p=n/LOOT26_ID_STRIDE,j=n%LOOT26_ID_STRIDE;if(p>=LOOT26_CAP||j>=LOOT26_SLOTS)return;Loot26Entry *e=loot26+p;if(!e->key||j>=e->count||e->kind[j]!=l->kind)return;if(l->used)e->taken|=1u<<j;else e->age[j]=l->age;}
static void loot26_local_row(unsigned p,unsigned j,int x,int y,int fx,int fy,int z,int kind){int id=LOOT26_ID_BASE+p*LOOT26_ID_STRIDE+j;for(int k=0;k<surv.nl;k++)if(loot_ids[k]==id){surv.l[k].x=x;surv.l[k].y=y;return;}if(surv.nl>=LMAX)return;Loot26Entry *e=loot26+p;int empty=j==LOOT26_SLOTS,item=empty?CLOTH:e->kind[j];int i=surv.nl++;surv.l[i]=(Loot){.x=x,.y=y,.fx=fx,.fy=fy,.floor=z,.container=kind,.kind=item,.used=empty||!!(e->taken&(1u<<j)),.condition=item==BAT?PZ_BAT_COND:item==AXE?PZ_AXE_COND:0,.age=empty?0:e->age[j]};loot_ids[i]=id;}
/* Only four adjacent fixtures, never scan the whole world every frame.
 * Rebind on tile/floor/reachability change (including doors opening). */
static void loot26_near(double px,double py){if(!sim_valid||!game_loaded||surv.dead||!CAT109_COUNT)return;int x=(int)px-ox,y=(int)py-oy,z=surv.floor;if(z<0||z>3||x<0||x>=SIDE||y<0||y>=SIDE)return;const unsigned char *g=level_grid(sim_grid,z);if(!g||(getflag(g,x,y)&BLOCK_SOLID))return;int mask=0,kinds[4]={0};for(int d=0;d<4;d++){int fx=x+sx4[d],fy=y+sy4[d];if(fx<0||fx>=SIDE||fy<0||fy>=SIDE)continue;int kind=(sim_meta[z][fy*SIDE+fx]>>2)&7;Loot probe={.container=kind,.fx=fx,.fy=fy};if(kind<1||kind>6||!loot_reachable(g,px-ox,py-oy,&probe))continue;kinds[d]=kind;mask|=1<<d;}
 if(loot26_last_x==(int)px&&loot26_last_y==(int)py&&loot26_last_z==z&&loot26_last_mask==mask)return;
 loot26_last_x=(int)px;loot26_last_y=(int)py;loot26_last_z=z;loot26_last_mask=mask;
 for(int d=0;d<4;d++){int kind=kinds[d];if(!kind)continue;int fx=x+sx4[d],fy=y+sy4[d],wx=ox+fx,wy=oy+fy;if(wx<0||wy<0||wx>=W10_MAX_COORD||wy>=W10_MAX_COORD)continue;G12Record *r=g12_get(wx/10,wy/10,0);if(!r||!loot26_chunk_new(r-records))continue;unsigned tile=z*100+(wy%10)*10+wx%10;int p=loot26_generate(r-records,tile,kind);if(p<0){surv.msg="Container history limit reached";continue;}Loot26Entry *e=loot26+p;/* Always include a used marker for genuinely empty containers. */
  for(unsigned j=0;j<e->count;j++)loot26_local_row(p,j,x,y,fx,fy,z,kind);if(!e->count)loot26_local_row(p,LOOT26_SLOTS,x,y,fx,fy,z,kind);
 }
}
static int loot26_write(FILE *f){uint32_t tag=LOOT26_TAG,crc=crc32(crc32(0,loot26_chunks,sizeof loot26_chunks),(const unsigned char*)loot26,sizeof loot26);return fwrite(&tag,1,4,f)==4&&fwrite(loot26_chunks,1,sizeof loot26_chunks,f)==sizeof loot26_chunks&&fwrite(loot26,1,sizeof loot26,f)==sizeof loot26&&fwrite(&crc,1,4,f)==4;}
static int loot26_read(FILE *f,int version,const G12Record *saved){loot26_count_load=0;memset(loot26_chunks_load,0,sizeof loot26_chunks_load);memset(loot26_load,0,sizeof loot26_load);if(version<11)return 1;uint32_t tag,crc;if(fread(&tag,1,4,f)!=4||tag!=LOOT26_TAG||fread(loot26_chunks_load,1,sizeof loot26_chunks_load,f)!=sizeof loot26_chunks_load||fread(loot26_load,1,sizeof loot26_load,f)!=sizeof loot26_load||fread(&crc,1,4,f)!=4||crc!=crc32(crc32(0,loot26_chunks_load,sizeof loot26_chunks_load),(const unsigned char*)loot26_load,sizeof loot26_load)||(version==11&&(fgetc(f)!=EOF||ferror(f))))return 0;
 for(unsigned i=0;i<G12_CAP;i++)if((loot26_chunks_load[i/8]&(1u<<(i%8)))&&(!saved[i].used||saved[i].has_loot))return 0;
 for(unsigned p=0;p<LOOT26_CAP;p++){Loot26Entry *e=loot26_load+p;if(!e->key)continue;unsigned id=(e->key-1)/400;if(id>=G12_CAP||!(loot26_chunks_load[id/8]&(1u<<(id%8)))||e->count>4||e->reserved||e->taken>=1u<<e->count||loot26_find(loot26_load,e->key)!=(int)p)return 0;for(unsigned j=0;j<e->count;j++)if(e->kind[j]>=ITEMS||(e->kind[j]>=ITEMS_BUILTIN&&!cat109[e->kind[j]-ITEMS_BUILTIN].usable)||!item12_age_valid(e->kind[j],e->age[j]))return 0;loot26_count_load++;}return loot26_count_load<=LOOT26_CAP*3/4;}
static void loot26_restore(int version){memcpy(loot26,loot26_load,sizeof loot26);memcpy(loot26_chunks,loot26_chunks_load,sizeof loot26_chunks);loot26_count=loot26_count_load;loot26_active=version>=11;loot26_invalidate();}
#endif
