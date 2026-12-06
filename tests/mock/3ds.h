#ifndef MOCK_3DS_H
#define MOCK_3DS_H
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#include <pthread.h>
#include <time.h>
#include <stdlib.h>
#include <unistd.h>
typedef uint32_t u32;typedef uint64_t u64;
typedef struct {short dx,dy;} circlePosition;typedef struct {unsigned short px,py;} touchPosition;
typedef struct {pthread_mutex_t mutex;pthread_cond_t cond;int signaled;} LightEvent;
#define RESET_ONESHOT 0
static inline void LightEvent_Init(LightEvent *e,int type){(void)type;pthread_mutex_init(&e->mutex,NULL);pthread_cond_init(&e->cond,NULL);e->signaled=0;}
static inline void LightEvent_Wait(LightEvent *e){pthread_mutex_lock(&e->mutex);while(!e->signaled)pthread_cond_wait(&e->cond,&e->mutex);e->signaled=0;pthread_mutex_unlock(&e->mutex);}
static inline void LightEvent_Signal(LightEvent *e){pthread_mutex_lock(&e->mutex);e->signaled=1;pthread_cond_signal(&e->cond);pthread_mutex_unlock(&e->mutex);}
typedef struct {pthread_t t;void (*fn)(void*);void *arg;} *Thread;
static inline void *mock_entry(void *p){Thread t=p;t->fn(t->arg);return NULL;}
static inline Thread threadCreate(void(*fn)(void*),void *arg,size_t stack,int prio,int core,bool detached){(void)stack;(void)prio;(void)core;(void)detached;Thread t=malloc(sizeof *t);if(!t)return NULL;t->fn=fn;t->arg=arg;if(pthread_create(&t->t,NULL,mock_entry,t)){free(t);return NULL;}return t;}
static inline int threadJoin(Thread t,uint64_t timeout){(void)timeout;return pthread_join(t->t,NULL);}
static inline void threadFree(Thread t){free(t);}
static inline void svcSleepThread(int64_t ns){struct timespec t={ns/1000000000LL,ns%1000000000LL};nanosleep(&t,NULL);}
static inline u64 osGetTime(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return (u64)t.tv_sec*1000+t.tv_nsec/1000000;}
static inline unsigned long linearSpaceFree(void){return 32u*1024*1024;}
#define GFX_TOP 0
#define GFX_BOTTOM 1
#define GFX_LEFT 0
#define GFX_RIGHT 1
static inline void gfxSet3D(bool on){(void)on;}
static inline float osGet3DSliderState(void){return 0.f;}
#define KEY_START 1
#define KEY_SELECT 4096
#define KEY_TOUCH 2
#define KEY_B 4
static inline void gfxInitDefault(void){}static inline void gfxExit(void){}static inline void consoleInit(int a,void *b){(void)a;(void)b;}static inline bool aptMainLoop(void){return false;}static inline void gspWaitForVBlank(void){}static inline void hidScanInput(void){}static inline u32 hidKeysDown(void){return 0;}static inline u32 hidKeysHeld(void){return 0;}static inline void hidTouchRead(touchPosition *t){*t=(touchPosition){0};}static inline void hidCircleRead(circlePosition *p){*p=(circlePosition){0};}
#define KEY_A 8
#define KEY_X 16
#define KEY_Y 32
#define KEY_L 64
#define KEY_R 128
#define KEY_DUP 256
#define KEY_DDOWN 512
#define KEY_DLEFT 1024
#define KEY_DRIGHT 2048
#define NDSP_INTERP_LINEAR 0
#define NDSP_FORMAT_MONO_PCM16 0
#define NDSP_FORMAT_STEREO_PCM16 1
#define NDSP_OUTPUT_STEREO 0
#define NDSP_WBUF_QUEUED 1
#define NDSP_WBUF_PLAYING 2
#define R_FAILED(x) ((x)<0)
typedef struct {void *data_vaddr;unsigned nsamples;int status;} ndspWaveBuf;
static inline int ndspInit(void){return -1;}static inline void ndspExit(void){}static inline void ndspSetOutputMode(int a){(void)a;}static inline void ndspChnReset(int a){(void)a;}static inline void ndspChnSetInterp(int a,int b){(void)a;(void)b;}static inline void ndspChnSetRate(int a,float b){(void)a;(void)b;}static inline void ndspChnSetFormat(int a,int b){(void)a;(void)b;}static inline void ndspChnSetMix(int a,float *b){(void)a;(void)b;}static inline void ndspChnWaveBufClear(int a){(void)a;}static inline void ndspChnWaveBufAdd(int a,ndspWaveBuf *b){(void)a;(void)b;}static inline void *linearAlloc(size_t n){return malloc(n);}static inline void linearFree(void *p){free(p);}static inline void DSP_FlushDataCache(void *p,size_t n){(void)p;(void)n;}
typedef int SwkbdState;
#define SWKBD_TYPE_NORMAL 0
#define SWKBD_BUTTON_CONFIRM 1
static inline void swkbdInit(SwkbdState *s,int t,int b,int l){(void)s;(void)t;(void)b;(void)l;}static inline void swkbdSetInitialText(SwkbdState *s,const char *t){(void)s;(void)t;}static inline int swkbdInputText(SwkbdState*s,char *v,size_t n){(void)s;(void)v;(void)n;return 0;}
#endif
