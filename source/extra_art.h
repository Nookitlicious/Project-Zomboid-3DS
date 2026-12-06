#ifndef PZ_EXTRA_ART_H
#define PZ_EXTRA_ART_H
#include "health_layout.h"
/* One optional 512x512 atlas, shared by zombie frames and original UI icons. */
static C2D_SpriteSheet extra_sheet,zombie_alt_sheet;
static C2D_Image zombie_alt_base;
static C2D_Image extra_base;
static const char *extra_status="not loaded";
static int extra_frames[8],extra_icons[16],extra_panels[2],extra_moodle_slots[32];
static void extra_load(const char *root,int used_pages){
 if(used_pages+2>21){extra_status="texture budget";return;}
 char path[160],magic[20]={0};int frames[8],icons[16],panels[2]={0},moodles[32]={0};HealthRegion regions[17];int have_regions=0;
 snprintf(path,sizeof path,"%sextra.txt",root);FILE *f=fopen(path,"r");if(!f){extra_status="extra.txt missing";return;}
 int ok=fscanf(f,"%19s",magic)==1&&(!strcmp(magic,"PZEXTRA1")||!strcmp(magic,"PZEXTRA2")||!strcmp(magic,"PZEXTRA3")||!strcmp(magic,"PZEXTRA4"));
 for(int i=0;i<8&&ok;i++)ok=fscanf(f,"%d",&frames[i])==1&&frames[i]>=0&&frames[i]<=4;
 for(int i=0;i<16&&ok;i++)ok=fscanf(f,"%d",&icons[i])==1&&(icons[i]==0||icons[i]==1);
 if(!strcmp(magic,"PZEXTRA2")||!strcmp(magic,"PZEXTRA3")||!strcmp(magic,"PZEXTRA4"))for(int i=0;i<2&&ok;i++)ok=fscanf(f,"%d",&panels[i])==1&&(panels[i]==0||panels[i]==1);
 if(!strcmp(magic,"PZEXTRA3")||!strcmp(magic,"PZEXTRA4")){int flag=0;ok=ok&&fscanf(f,"%d",&flag)==1&&(flag==0||flag==1);if(ok&&flag){for(int i=0;i<17&&ok;i++)ok=fscanf(f,"%d %d %d %d",&regions[i].x,&regions[i].y,&regions[i].w,&regions[i].h)==4;have_regions=ok&&health_regions_valid(regions);if(!have_regions)panels[0]=0;}}
 if(!strcmp(magic,"PZEXTRA4"))for(int i=0;i<32&&ok;i++)ok=fscanf(f,"%d",&moodles[i])==1&&(moodles[i]==0||moodles[i]==1);
 fclose(f);if(!ok){extra_status="invalid extra.txt";return;}
 snprintf(path,sizeof path,"%sextra.t3x",root);extra_sheet=C2D_SpriteSheetLoad(path);if(!extra_sheet){extra_status="extra.t3x load failed";return;}
 extra_base=C2D_SpriteSheetGetImage(extra_sheet,0);if(!extra_base.tex||!extra_base.subtex||extra_base.subtex->width!=512||extra_base.subtex->height!=512){C2D_SpriteSheetFree(extra_sheet);extra_sheet=NULL;extra_status="invalid extra texture dimensions";return;}
 if(!have_regions)panels[0]=0;
 if(have_regions&&panels[0])memcpy(health_regions,regions,sizeof regions);
 extra_status="OK";memcpy(extra_moodle_slots,moodles,sizeof moodles);memcpy(extra_frames,frames,sizeof frames);memcpy(extra_icons,icons,sizeof icons);memcpy(extra_panels,panels,sizeof panels);C3D_TexSetFilter(extra_base.tex,GPU_NEAREST,GPU_NEAREST);
}
static void zombie_alt_load(const char *root){char path[160];snprintf(path,sizeof path,"%szombie_outfit.t3x",root);zombie_alt_sheet=C2D_SpriteSheetLoad(path);if(!zombie_alt_sheet)return;zombie_alt_base=C2D_SpriteSheetGetImage(zombie_alt_sheet,0);if(!zombie_alt_base.tex||!zombie_alt_base.subtex||zombie_alt_base.subtex->width!=512||zombie_alt_base.subtex->height!=256){C2D_SpriteSheetFree(zombie_alt_sheet);zombie_alt_sheet=NULL;return;}C3D_TexSetFilter(zombie_alt_base.tex,GPU_LINEAR,GPU_LINEAR);}
static C2D_Image zombie_image(int alt,int dir,int frame,Tex3DS_SubTexture *uv){int slot=dir*4+frame,alternate=alt&&zombie_alt_sheet;float h=alternate?256.f:512.f;*uv=(Tex3DS_SubTexture){.width=64,.height=64,.left=(slot%8*64+.5f)/512.f,.right=(slot%8*64+63.5f)/512.f,.top=1.f-(slot/8*64+.5f)/h,.bottom=1.f-(slot/8*64+63.5f)/h};return (C2D_Image){alternate?zombie_alt_base.tex:extra_base.tex,uv};}
static int extra_draw(int x,int y,int size,float dx,float dy,float z,float scale){
 if(!extra_sheet)return 0;
 Tex3DS_SubTexture uv={.width=size,.height=size,.left=x/512.f,.right=(x+size)/512.f,.top=1-y/512.f,.bottom=1-(y+size)/512.f};
 C2D_Image img={extra_base.tex,&uv};return C2D_DrawImageAt(img,dx,dy,z,NULL,scale,scale);
}
static int extra_panel(int id,float dx,float dy,float w,float h){if(id<0||id>1||!extra_sheet||!extra_panels[id])return 0;int x=id?128:0,y=288,sw=128,sh=id?32:128;Tex3DS_SubTexture uv={.width=sw,.height=sh,.left=x/512.f,.right=(x+sw)/512.f,.top=1-y/512.f,.bottom=1-(y+sh)/512.f};C2D_Image img={extra_base.tex,&uv};return C2D_DrawImageAt(img,dx,dy,.45f,NULL,w/sw,h/sh);}
static int extra_zombie_tinted(int variant,int dir,int state,float phase,float x,float y,float z,float scale,const C2D_ImageTint *tint){if(dir<0||dir>=8)return 0;int use_alt=zombie_alt_sheet&&(variant==2||!extra_sheet||!extra_frames[dir]);int n=use_alt?4:extra_frames[dir];if(!n||(!use_alt&&!extra_sheet))return 0;int frame=state&&n>1?1+(int)fmodf(phase*6,n-1):0;Tex3DS_SubTexture uv;C2D_Image im=zombie_image(use_alt,dir,frame,&uv);return C2D_DrawImageAt(im,x,y,z,tint,scale,scale);}
static int extra_zombie(int variant,int dir,int state,float phase,float x,float y,float z,float scale){return extra_zombie_tinted(variant,dir,state,phase,x,y,z,scale,NULL);}
static int extra_icon(int id,int x,int y,int size){if(id<0||id>=16||!extra_icons[id])return 0;return extra_draw(id%16*32,256,32,x,y,.6f,size/32.f);}
static int expansion_icons[5];
static void expansion_icons_load(const char *root){char p[160];snprintf(p,sizeof p,"%sitem21.txt",root);FILE *f=fopen(p,"r");if(!f)return;for(int i=0;i<5;i++)if(fscanf(f,"%d",&expansion_icons[i])!=1||expansion_icons[i]!=1)expansion_icons[i]=0;fclose(f);}
static int new23_icons[16];
static void icons23_load(const char *root){char p[160];snprintf(p,sizeof p,"%sitem23.txt",root);FILE *f=fopen(p,"r");if(!f)return;for(int i=0;i<16;i++)if(fscanf(f,"%d",&new23_icons[i])!=1||new23_icons[i]!=1)new23_icons[i]=0;fclose(f);}
static int item_art(int id,float x,float y,float z,float scale){if(id<0||id>=ITEMS)return 0;if(id>=ITEMS_BUILTIN)return icon12_draw(id,x,y,z,scale);if(id>=SEEDS)return id-SEEDS<16&&new23_icons[id-SEEDS]&&extra_draw((id-SEEDS)*32,480,32,x,y,z,scale);if(id<EMPTY_BOTTLE)return extra_icons[id]&&extra_draw(id*32,256,32,x,y,z,scale);int i=id-EMPTY_BOTTLE;if(i>=5)return i-5<5&&expansion_icons[i-5]&&extra_draw((i-5)*32,448,32,x,y,z,scale);return new_item_icons[i]&&extra_draw(128+i%4*32,320+i/4*32,32,x,y,z,scale);}
static int moodle_level(float value,float threshold,float range){if(value<threshold)return 0;return 1+(int)fminf(3.f,(value-threshold)/range*4.f);}
/* Existing PZEXTRA4 slots: retain their exact index order. New conditions use text fallback. */
#define DASH_MOODLES 12
static const char *moodle_names[DASH_MOODLES]={"Hungry","Thirsty","Exertion","Bleeding","Sick","Pain","Heavy load","Injury","Drowsy","Wet","Cold","Hot"};
static const char *moodle_short[DASH_MOODLES]={"HNG","WTR","END","BLD","SICK","PAIN","LOAD","HP","ZZZ","WET","COLD","HOT"};
static const char *moodle_desc[DASH_MOODLES]={"Eat available food to restore hunger.","Drink clean water to restore thirst.","Stop running or rest to recover stamina.","Treat bleeding wounds in Health.","Symptoms of illness; monitor health.","Treat injuries; painkillers can reduce pain.","Carry less weight to improve movement.","Overall health is reduced; inspect injuries.","Rest or sleep to recover fatigue.","Find shelter and allow clothing to dry.","Body temperature below normal.","Body temperature above normal."};
static void moodle_levels(const Survival *s,int *levels){float pain=0;for(int i=0;i<PARTS;i++)pain+=body_severity(&s->body.part[i]);if(s->pain_relief>0)pain*=.35f;
 int v[DASH_MOODLES]={moodle_level(100-s->hunger,15,85),moodle_level(100-s->thirst,15,85),moodle_level(100-s->stamina,25,75),moodle_level(s->bleeding,.01f,1.f),s->body.infected&&s->body.infection_time>240?moodle_level(s->body.infection_time,240,300):0,moodle_level(pain,.2f,2.f),moodle_level(inv_weight(s),INV_CAP,8.f),moodle_level(100-s->hp,10,90),moodle_level(s->fatigue,25,75),moodle_level(s->wetness,20,80),moodle_level(37-s->temperature,.5f,2.5f),moodle_level(s->temperature-37,.5f,2.5f)};memcpy(levels,v,sizeof v);}
static u32 moodle_color(int l){return l==1?C2D_Color32(120,104,69,255):l==2?C2D_Color32(170,115,45,255):l==3?C2D_Color32(162,64,39,255):C2D_Color32(129,29,29,255);}
static int moodle_art(int i,int l,int x,int y,int size){return i>=0&&i<8&&l>=1&&l<=4&&extra_moodle_slots[(l-1)*8+i]&&extra_draw(256+i*32,320+(l-1)*32,32,x,y,.65f,size/32.f);}
static C2D_SpriteSheet combat_sheet;static C2D_Image combat_base;
static void combat_art_load(const char *root){char p[160];snprintf(p,sizeof p,"%szombie_combat.t3x",root);combat_sheet=C2D_SpriteSheetLoad(p);if(!combat_sheet)return;combat_base=C2D_SpriteSheetGetImage(combat_sheet,0);if(!combat_base.tex||!combat_base.subtex||combat_base.subtex->width!=512||combat_base.subtex->height!=512){C2D_SpriteSheetFree(combat_sheet);combat_sheet=NULL;return;}C3D_TexSetFilter(combat_base.tex,GPU_NEAREST,GPU_NEAREST);}
static int combat_art_draw(int gender,int dir,int frame,float x,float y,float z,float scale){if(!combat_sheet||dir<0||dir>=8||frame<0||frame>=4)return 0;int slot=!!gender*32+dir*4+frame;float u=slot%8*64,v=slot/8*64;Tex3DS_SubTexture uv={.width=64,.height=64,.left=u/512,.right=(u+64)/512,.top=1-v/512,.bottom=1-(v+64)/512};C2D_Image im={combat_base.tex,&uv};return C2D_DrawImageAt(im,x-32*scale,y-46.72f*scale,z,NULL,scale,scale);}
static C2D_SpriteSheet zombie_action_sheet;static C2D_Image zombie_action_base;
static void zombie_action_load(const char *root){char p[160];snprintf(p,sizeof p,"%szombie_action.t3x",root);zombie_action_sheet=C2D_SpriteSheetLoad(p);if(!zombie_action_sheet)return;zombie_action_base=C2D_SpriteSheetGetImage(zombie_action_sheet,0);if(!zombie_action_base.tex||!zombie_action_base.subtex||zombie_action_base.subtex->width!=512||zombie_action_base.subtex->height!=256){C2D_SpriteSheetFree(zombie_action_sheet);zombie_action_sheet=NULL;return;}C3D_TexSetFilter(zombie_action_base.tex,GPU_NEAREST,GPU_NEAREST);}
static int zombie_action_draw(int gender,int dir,int frame,float x,float y,float z,float sc){if(!zombie_action_sheet||dir<0||dir>=8||frame<0||frame>1)return 0;int slot=!!gender*16+dir*2+frame;float u=slot%8*64,v=slot/8*64;Tex3DS_SubTexture uv={.width=64,.height=64,.left=u/512,.right=(u+64)/512,.top=1-v/256,.bottom=1-(v+64)/256};C2D_Image im={zombie_action_base.tex,&uv};return C2D_DrawImageAt(im,x-32*sc,y-60*sc,z,NULL,sc,sc);}
static C2D_SpriteSheet zombie_crawl_sheet;static C2D_Image zombie_crawl_base;
static void zombie_crawl_load(const char *root){char p[160];snprintf(p,sizeof p,"%szombie_crawl.t3x",root);zombie_crawl_sheet=C2D_SpriteSheetLoad(p);if(!zombie_crawl_sheet)return;zombie_crawl_base=C2D_SpriteSheetGetImage(zombie_crawl_sheet,0);if(!zombie_crawl_base.tex||!zombie_crawl_base.subtex||zombie_crawl_base.subtex->width!=512||zombie_crawl_base.subtex->height!=256){C2D_SpriteSheetFree(zombie_crawl_sheet);zombie_crawl_sheet=NULL;return;}C3D_TexSetFilter(zombie_crawl_base.tex,GPU_NEAREST,GPU_NEAREST);}
static int zombie_crawl_draw(int gender,int dir,int frame,float x,float y,float z,float sc){if(!zombie_crawl_sheet||dir<0||dir>=8||frame<0||frame>1)return 0;int slot=!!gender*16+dir*2+frame;float u=slot%8*64,v=slot/8*64;Tex3DS_SubTexture uv={.width=64,.height=64,.left=u/512,.right=(u+64)/512,.top=1-v/256,.bottom=1-(v+64)/256};C2D_Image im={zombie_crawl_base.tex,&uv};return C2D_DrawImageAt(im,x-32*sc,y-60*sc,z,NULL,sc,sc);}
static void extra_free(void){if(zombie_crawl_sheet)C2D_SpriteSheetFree(zombie_crawl_sheet);if(zombie_action_sheet)C2D_SpriteSheetFree(zombie_action_sheet);if(combat_sheet)C2D_SpriteSheetFree(combat_sheet);if(extra_sheet)C2D_SpriteSheetFree(extra_sheet);if(zombie_alt_sheet)C2D_SpriteSheetFree(zombie_alt_sheet);}
#endif
