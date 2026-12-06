#ifndef PZ_ACTOR_STREAM12_H
#define PZ_ACTOR_STREAM12_H
/* PZHD3: sorted 9-byte frame rows; compact 64px RGBA4, 16 cells per page.
 * Optional private owner-rendered art. Up to eight 128KiB GPU pages resident.
 * Cache uploads happen before any draw, after synchronized frame begin. */
#define AS12_MAX_FRAMES 98304
#define AS12_MAX_PAGES 8192
#define AS12_MAX_SLOTS 8
#define AS12_PAGE_BYTES (256u*256u*2u)
#define AS12_RESERVE (5u*1048576u)
typedef struct {unsigned key;unsigned short page;unsigned char x,y;} AS12Frame;
static AS12Frame *as12_frames;
static FILE *as12_file;
static unsigned as12_n,as12_p,as12_base,as12_slots,as12_tick,as12_budget;
static struct {C3D_Tex tex;int page;unsigned used;int pin;} as12_cache[AS12_MAX_SLOTS];
static unsigned char *as12_stage;
static unsigned char as12_bad[AS12_MAX_PAGES];
static const char *as12_open_reason="not opened",*as12_reason="not drawn",*as12_route="NOT DRAWN";
static int as12_look,as12_state,as12_dir,as12_page=-1;
static unsigned as12_zok,as12_zmiss;
static unsigned as12_resident_count(void){unsigned n=0;for(unsigned i=0;i<as12_slots;i++)n+=as12_cache[i].page>=0;return n;}
static void as12_diag_reset(void){as12_route="NOT DRAWN";as12_reason="not drawn";as12_page=-1;as12_zok=as12_zmiss=0;}
static int as12_result(int actor,const char *why,int ok){if(actor==0){as12_reason=why;as12_route=ok?"ORIGINAL":"MARKER";}else if(actor==1){if(ok)as12_zok++;else as12_zmiss++;}return ok;}

static void as12_close(void){if(as12_file)fclose(as12_file);as12_file=NULL;free(as12_frames);as12_frames=NULL;free(as12_stage);as12_stage=NULL;for(unsigned i=0;i<as12_slots;i++)C3D_TexDelete(&as12_cache[i].tex);as12_slots=as12_n=as12_p=0;}
static unsigned as12_key(int actor,int look,int state,int dir,int k){return (((((unsigned)actor*128+look)*256+state)*8+dir)*8+k);}
static unsigned as12_lower(unsigned key){unsigned lo=0,hi=as12_n;while(lo<hi){unsigned mid=lo+(hi-lo)/2;if(as12_frames[mid].key<key)lo=mid+1;else hi=mid;}return lo;}
static int as12_open(const char *path){
 as12_close();as12_open_reason="file missing/unreadable";memset(as12_bad,0,sizeof as12_bad);FILE *f=fopen(path,"rb");if(!f)return 0;as12_open_reason="invalid header/index";unsigned char h[16];if(fread(h,1,16,f)!=16||memcmp(h,"PZHD3\0\0\0",8)){fclose(f);return 0;}unsigned p=w10_u32(h+8),n=w10_u32(h+12);if(!p||p>AS12_MAX_PAGES||!n||n>AS12_MAX_FRAMES||n>p*16){fclose(f);return 0;}
 unsigned base=16+n*9;long size=(long)base+(long)p*(AS12_PAGE_BYTES+4);if(fseek(f,0,SEEK_END)||ftell(f)!=size||fseek(f,16,SEEK_SET)){fclose(f);return 0;}
 AS12Frame *rows=calloc(n,sizeof *rows);unsigned char *used=calloc(p*16,1);int ok=rows&&used;if(!ok)as12_open_reason="index allocation failed";unsigned prev=0;
 for(unsigned i=0;ok&&i<n;i++){unsigned char b[9];if(fread(b,1,9,f)!=9){ok=0;break;}unsigned actor=b[0],look=b[1],state=b[2],dir=b[3],k=b[4],page=b[5]|(unsigned)b[6]<<8,x=b[7],y=b[8];unsigned key=as12_key(actor,look,state,dir,k);
  if(actor>1||look>=(actor?8:96)||state>CHAR_GUN_RELOAD||dir>7||k>=CHAR_FRAMES||page>=p||x>=4||y>=4||(i&&key<=prev)||(k&&(!i||key!=prev+1||rows[i-1].page!=page))||used[page*16+y*4+x]){ok=0;break;}used[page*16+y*4+x]=1;rows[i]=(AS12Frame){key,page,x,y};prev=key;}
 free(used);if(!ok){free(rows);fclose(f);return 0;}as12_frames=rows;as12_file=f;as12_n=n;as12_p=p;as12_base=base;as12_stage=malloc(AS12_PAGE_BYTES);if(!as12_stage){as12_open_reason="staging allocation failed";as12_close();return 0;}
 for(unsigned i=0;i<AS12_MAX_SLOTS;i++){if(linearSpaceFree()<AS12_RESERVE+AS12_PAGE_BYTES){as12_open_reason="memory reserve";break;}if(!C3D_TexInit(&as12_cache[i].tex,256,256,GPU_RGBA4)){as12_open_reason="GPU allocation failed";break;}as12_cache[i].page=-1;as12_cache[i].used=0;as12_cache[i].pin=0;C3D_TexSetFilter(&as12_cache[i].tex,GPU_LINEAR,GPU_LINEAR);as12_slots++;}if(!as12_slots){as12_close();return 0;}as12_open_reason="ready";return 1;
}
static int as12_frame(int actor,int look,int state,int dir,float phase){if(!as12_file||actor<0||actor>1||look<0||look>=(actor?8:96)||state<0||state>CHAR_GUN_RELOAD||dir<0||dir>7)return -1;/* Atlas front is screen south (0); engine north is 0. Apply once in shared lookup for request and draw. */unsigned key=as12_key(actor,look,state,(dir+4)&7,0),first=as12_lower(key),n=as12_lower(key+8)-first;if(!n||((state==CHAR_WALK||state==CHAR_RUN||state==CHAR_SPRINT||state==CHAR_GUN_WALK||state==CHAR_GUN_BACK||state==CHAR_SNEAK)&&n<2))return -1;int k=char_frame_index(state,n,phase);return k>=0&&k<(int)n?(int)first+k:-1;}
/* Original-only substitutes: no legacy sheets, no direction remap beyond the verified +4. */
static int as12_alt_state(int actor,int state){
 if(actor){if(state==CHAR_ATTACK||state==CHAR_WALK)return CHAR_IDLE;if(state==CHAR_SHOVE||state==CHAR_REACT||state==CHAR_SIT)return CHAR_DEATH;return -1;}
 switch(state){case CHAR_RUN:case CHAR_SPRINT:case CHAR_LIMP:case CHAR_SNEAK:case CHAR_AIM_WALK:case CHAR_AIM_BACK:case CHAR_GUN_WALK:case CHAR_GUN_BACK:return CHAR_WALK;
 case CHAR_WINDOW_FULL:return CHAR_WINDOW;case CHAR_FENCE_FULL:return CHAR_FENCE;case CHAR_GUN_AIM:case CHAR_GUN_FIRE:return CHAR_AIM;
 case CHAR_DEATH:case CHAR_SLEEP:return -1;default:return CHAR_IDLE;}
}
/* Only compatible locomotion substitutions retain an equipped prop. Other actions
 * may need free hands, so prefer their exact original unarmed animation. */
static int as12_equipped_alt(int look,int state){
 look%=32;if(look<8)return -1;
 switch(state){
 case CHAR_RUN:case CHAR_SPRINT:case CHAR_LIMP:case CHAR_SNEAK:return CHAR_WALK;
 case CHAR_SNEAK_IDLE:return CHAR_IDLE;
 case CHAR_AIM:return look>=24?CHAR_GUN_AIM:-1;
 case CHAR_AIM_WALK:return look>=24?CHAR_GUN_WALK:CHAR_WALK;
 case CHAR_AIM_BACK:return look>=24?CHAR_GUN_BACK:-1;
 default:return -1;}
}
static int as12_resolve(int actor,int look,int state,int dir,float phase){
 int i=as12_frame(actor,look,state,dir,phase);if(i>=0)return i;
 if(!actor&&look%32>=8){int equipped=as12_equipped_alt(look,state);if(equipped>=0){i=as12_frame(actor,look,equipped,dir,phase);if(i>=0)return i;}i=as12_frame(actor,(look/32)*32+look%8,state,dir,phase);if(i>=0)return i;look=(look/32)*32+look%8;}
 int alt=as12_alt_state(actor,state);return alt>=0?as12_frame(actor,look,alt,dir,phase):-1;
}
static void as12_begin(void){as12_budget=2;as12_tick++;for(unsigned i=0;i<as12_slots;i++)as12_cache[i].pin=0;}
static int as12_resident(unsigned p){for(unsigned i=0;i<as12_slots;i++)if(as12_cache[i].page==(int)p)return (int)i;return -1;}
static int as12_request(int actor,int look,int state,int dir,float phase){int f=as12_resolve(actor,look,state,dir,phase);if(f<0)return 0;unsigned p=as12_frames[f].page;if(as12_bad[p])return 0;int s=as12_resident(p);if(s<0){if(!as12_budget)return 0;s=-1;for(unsigned i=0;i<as12_slots;i++)if(!as12_cache[i].pin&&(s<0||as12_cache[i].page<0||(as12_cache[s].page>=0&&as12_cache[i].used<as12_cache[s].used)))s=i;if(s<0)return 0;as12_budget--;unsigned char c[4];if(fseek(as12_file,(long)as12_base+(long)p*(AS12_PAGE_BYTES+4),SEEK_SET)||fread(as12_stage,1,AS12_PAGE_BYTES,as12_file)!=AS12_PAGE_BYTES||fread(c,1,4,as12_file)!=4||crc32(0,as12_stage,AS12_PAGE_BYTES)!=w10_u32(c)){as12_bad[p]=1;return 0;}memcpy(as12_cache[s].tex.data,as12_stage,AS12_PAGE_BYTES);C3D_TexFlush(&as12_cache[s].tex);as12_cache[s].page=p;}as12_cache[s].pin=1;as12_cache[s].used=as12_tick;return 1;}
static int as12_draw(int actor,int look,int state,int dir,float phase,float x,float y,float z,float scale,const C2D_ImageTint *tint){
 if(actor==0){as12_look=look;as12_state=state;as12_dir=dir;as12_page=-1;}
 int exact=as12_frame(actor,look,state,dir,phase),i=as12_resolve(actor,look,state,dir,phase);if(i<0)return as12_result(actor,as12_file?"clip absent":as12_open_reason,0);
 AS12Frame a=as12_frames[i];int slot=as12_resident(a.page);const char *why=i==exact?"frame drawn":"original alternate clip";
 if(as12_bad[a.page]||slot<0){
  /* A resident original pose may bridge cache contention. Use same direction and same look first. */
  int alt=as12_alt_state(actor,state);int f=alt>=0?as12_frame(actor,look,alt,dir,phase):-1;
  if(!actor&&look%32>=8){int q=as12_frame(actor,(look/32)*32+look%8,state,dir,phase);if(q>=0&&as12_resident(as12_frames[q].page)>=0)f=q;}
  if(f>=0&&!as12_bad[as12_frames[f].page]&&as12_resident(as12_frames[f].page)>=0){a=as12_frames[f];slot=as12_resident(a.page);why="original alternate resident";}
  else if(actor==1){
   int found=0;for(int l=0;l<8&&!found;l++)if(l!=look){int q=as12_frame(actor,l,state,dir,phase);if(q>=0&&!as12_bad[as12_frames[q].page]&&as12_resident(as12_frames[q].page)>=0){a=as12_frames[q];slot=as12_resident(a.page);why="original resident zombie variant";found=1;}}
   if(!found)return as12_result(actor,as12_bad[a.page]?"page CRC/read failed":"page not resident",0);
  }else return as12_result(actor,as12_bad[a.page]?"page CRC/read failed":"page not resident",0);
 }
 if(actor==0)as12_page=a.page;float u=a.x*64,v=a.y*64;Tex3DS_SubTexture uv={.width=64,.height=64,.left=(u+.5f)/256,.right=(u+63.5f)/256,.top=1-(v+.5f)/256,.bottom=1-(v+63.5f)/256};C2D_Image im={&as12_cache[slot].tex,&uv};int ok=C2D_DrawImageAt(im,x,y,z,tint,scale,scale);return as12_result(actor,ok?why:"GPU draw rejected",ok);
}
#endif
