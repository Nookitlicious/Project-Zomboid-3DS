#ifndef PZ_UI_SKIN1014_H
#define PZ_UI_SKIN1014_H
/* Lightweight original monochrome glyphs. No new texture allocations. */
enum {UI_HOME,UI_BAG,UI_HEART,UI_HAMMER,UI_MAP,UI_MORE,UI_SKILL,UI_SETTINGS,UI_AIM,UI_BOOT,UI_HAND};
static const unsigned char ui_glyphs[][8]={{0x18,0x3c,0x7e,0xff,0x7e,0x66,0x66,0x66},{0x18,0x24,0x7e,0x42,0x5a,0x5a,0x42,0x7e},{0x66,0xff,0xff,0x7e,0x3c,0x18,0,0},{0x78,0x7c,0x1c,0x38,0x70,0xe0,0xc0,0x80},{0xe7,0xa5,0xbd,0xa5,0xa5,0xbd,0xa5,0xe7},{0,0,0,0xdb,0xdb,0,0,0},{1,1,0xd,0xd,0x6d,0x6d,0x6d,0x7f},{0x18,0x5a,0x7e,0xe7,0xe7,0x7e,0x5a,0x18},{0x18,0x7e,0x42,0xc3,0xc3,0x42,0x7e,0x18},{0x38,0x38,0x38,0x38,0x3f,0x3f,0x7e,0},{0x10,0x54,0x54,0x7c,0x7e,0x3e,0x3c,0x18}};
#include "ui_art11b.h"
static C3D_Tex ui_art11b_tex;
static int ui_art11b_ready;
static void ui_art11b_init(void){if(linearSpaceFree()<5u*1048576u+32768u||!C3D_TexInit(&ui_art11b_tex,128,128,GPU_RGBA4))return;memcpy(ui_art11b_tex.data,ui_art11b_pixels,sizeof ui_art11b_pixels);C3D_TexFlush(&ui_art11b_tex);C3D_TexSetFilter(&ui_art11b_tex,GPU_LINEAR,GPU_LINEAR);ui_art11b_ready=1;}
static void ui_art11b_free(void){if(ui_art11b_ready)C3D_TexDelete(&ui_art11b_tex);ui_art11b_ready=0;}
static void ui_art11b_draw(int a,int b,int w,int h,float x,float y,float dw,float dh){Tex3DS_SubTexture uv={.width=w,.height=h,.left=a/128.f,.right=(a+w)/128.f,.top=1-b/128.f,.bottom=1-(b+h)/128.f};C2D_Image im={&ui_art11b_tex,&uv};C2D_DrawImageAt(im,x,y,.60f,NULL,dw/w,dh/h);}
static int ui_body_art(float x,float y,float w,float h){return extra_panel(0,x,y,w,h);}
static void ui_glyph_scaled(int id,float x,float y,float scale,u32 color){if(id<0||id>=11)return;if(ui_art11b_ready){ui_art11b_draw(id%4*20,id/4*20,20,20,x,y,8*scale,8*scale);return;}for(int row=0;row<8;row++){unsigned b=ui_glyphs[id][row];for(int col=0;col<8;){if(!(b&(0x80u>>col))){col++;continue;}int a=col;while(col<8&&(b&(0x80u>>col)))col++;hud_rect(x+a*scale,y+row*scale,(col-a)*scale,scale,color);}}}
static void ui_glyph(int id,int x,int y,u32 color){ui_glyph_scaled(id,x,y,1,color);}
static void ui_frame(int x,int y,int w,int h,int selected){
 if(w<5||h<5){hud_rect(x,y,w,h,selected?active:panel);return;}
 u32 border=selected?active_edge:edge,fill=selected?active:panel;
 hud_rect(x+2,y,w-4,h,border);hud_rect(x,y+2,w,h-4,border);hud_rect(x+1,y+1,w-2,h-2,border);
 hud_rect(x+2,y+1,w-4,h-2,fill);hud_rect(x+1,y+2,w-2,h-4,fill);
}
static void ui_titlebar(int x,int y,int w,int h){ui_frame(x,y,w,h,0);hud_rect(x+3,y+2,w-6,1,C2D_Color32(47,49,48,255));}
static void ui_center(int x,int y,int w,float size,u32 color,const char *str){C2D_Text t;float tw=0,th=0;C2D_TextParse(&t,hud_buf,str);C2D_TextOptimize(&t);C2D_TextGetDimensions(&t,size,size,&tw,&th);if(tw>w-4&&tw>0){size*=(w-4)/tw;tw=w-4;}C2D_DrawText(&t,C2D_WithColor,x+(w-tw)/2,y,.7f,size,size,color);}
static void ui_navcell(int x,int y,int w,int h,int glyph,const char *label,int selected){ui_frame(x,y,w,h,selected);ui_glyph_scaled(glyph,x+(w-14)/2,y+2,1.75f,selected?ink:muted);ui_center(x,y+16,w,.34f,ink,label);}
static void ui_listrow(int x,int y,int w,int h,int selected,int row){hud_rect(x,y,w,h,selected?active:row%2?C2D_Color32(23,25,26,255):C2D_Color32(14,16,17,255));hud_rect(x,y+h-1,w,1,selected?active_edge:C2D_Color32(43,45,44,255));if(selected){hud_rect(x,y,w,1,active_edge);hud_rect(x,y+h-1,w,1,active_edge);}}
static void ui_meter(int x,int y,int w,int h,float f,u32 color){ui_frame(x,y,w,h,0);if(f>0)hud_rect(x+1,y+1,(w-2)*fminf(1,f),h-2,color);}
#endif
