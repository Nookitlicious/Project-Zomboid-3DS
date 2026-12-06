#ifndef MOCK_C2D_H
#define MOCK_C2D_H
#include <stdint.h>
#include <stdlib.h>
#include <stdbool.h>
#include <string.h>
#define C3D_DEFAULT_CMDBUF_SIZE 65536
#define GPU_RGBA4 0
#define GPU_NEAREST 0
#define GPU_LINEAR 1
#define C3D_FRAME_SYNCDRAW 0
#define C2D_WithColor 1
typedef struct {void *data;} C3D_Tex;
typedef struct {uint16_t width,height;float left,top,right,bottom;} Tex3DS_SubTexture;
typedef struct {C3D_Tex *tex;const Tex3DS_SubTexture *subtex;} C2D_Image;
typedef void *C2D_SpriteSheet;typedef void *C2D_TextBuf;typedef int C2D_Text;typedef int C2D_ImageTint;typedef int C3D_RenderTarget;
static inline void C2D_PlainImageTint(C2D_ImageTint *t,uint32_t c,float a){(void)t;(void)c;(void)a;}
static inline bool C3D_TexInit(C3D_Tex *t,int w,int h,int fmt){(void)fmt;t->data=calloc(w*h,2);return t->data!=NULL;}
static inline void C3D_TexDelete(C3D_Tex *t){free(t->data);t->data=NULL;}static inline void C3D_TexFlush(C3D_Tex *t){(void)t;}static inline void C3D_TexSetFilter(C3D_Tex*t,int a,int b){(void)t;(void)a;(void)b;}
static inline bool C3D_Init(size_t x){(void)x;return true;}static inline bool C2D_Init(size_t x){(void)x;return true;}static inline void C2D_Prepare(void){}static inline C3D_RenderTarget *C2D_CreateScreenTarget(int a,int b){(void)a;(void)b;return NULL;}static inline bool C3D_FrameBegin(int x){(void)x;return true;}static inline void C3D_FrameEnd(int x){(void)x;}static inline void C3D_Fini(void){}static inline void C2D_Fini(void){}
static inline C2D_SpriteSheet C2D_SpriteSheetLoad(const char *p){(void)p;return NULL;}static inline C2D_Image C2D_SpriteSheetGetImage(C2D_SpriteSheet s,int i){(void)s;(void)i;return (C2D_Image){0};}static inline void C2D_SpriteSheetFree(C2D_SpriteSheet s){(void)s;}
static inline uint32_t C2D_Color32(int a,int b,int c,int d){return a|b<<8|c<<16|(uint32_t)d<<24;}static inline void C2D_DrawRectSolid(float x,float y,float z,float w,float h,uint32_t c){(void)x;(void)y;(void)z;(void)w;(void)h;(void)c;}static inline bool C2D_DrawImageAt(C2D_Image i,float x,float y,float z,const C2D_ImageTint *t,float a,float b){(void)i;(void)x;(void)y;(void)z;(void)t;(void)a;(void)b;return true;}static inline void C2D_AlphaImageTint(C2D_ImageTint *t,float a){(void)t;(void)a;}
static inline C2D_TextBuf C2D_TextBufNew(size_t x){(void)x;return NULL;}static inline void C2D_TextBufDelete(C2D_TextBuf b){(void)b;}static inline void C2D_TextBufClear(C2D_TextBuf b){(void)b;}static inline void C2D_TextParse(C2D_Text *t,C2D_TextBuf b,const char *s){(void)t;(void)b;(void)s;}static inline void C2D_TextOptimize(C2D_Text *t){(void)t;}static inline void C2D_DrawText(C2D_Text *t,int f,float x,float y,float z,float a,float b,...){(void)t;(void)f;(void)x;(void)y;(void)z;(void)a;(void)b;}static inline void C2D_TargetClear(C3D_RenderTarget*t,uint32_t c){(void)t;(void)c;}static inline void C2D_SceneBegin(C3D_RenderTarget*t){(void)t;}
static inline void C2D_DrawEllipseSolid(float x,float y,float z,float w,float h,uint32_t c){C2D_DrawRectSolid(x,y,z,w,h,c);}
static inline void C2D_TextGetDimensions(C2D_Text*t,float sx,float sy,float*w,float*h){(void)t;*w=10*sx;*h=10*sy;}
#endif
