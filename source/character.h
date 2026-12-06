#ifndef PZ_CHARACTER_H
#define PZ_CHARACTER_H
#include <math.h>
#define CHAR_STATES 34
#define CHAR_PAGES 10
enum {CHAR_IDLE,CHAR_WALK,CHAR_RUN,CHAR_SNEAK_IDLE,CHAR_SNEAK,CHAR_AIM,CHAR_ATTACK,CHAR_WINDOW,CHAR_DEATH,CHAR_SPRINT,CHAR_SHOVE,CHAR_FENCE,CHAR_BAT,CHAR_AXE,CHAR_STOMP,CHAR_LIMP,CHAR_EAT,CHAR_DRINK,CHAR_BANDAGE,CHAR_LOOT,CHAR_SIT,CHAR_AIM_WALK,CHAR_AIM_BACK,CHAR_CRAFT,CHAR_DOOR,CHAR_WIN_OPEN,CHAR_WIN_CLOSE,CHAR_WIN_SMASH,CHAR_SLEEP,CHAR_SIT_IN,CHAR_SIT_OUT,CHAR_REACT,CHAR_WINDOW_FULL,CHAR_FENCE_FULL,CHAR_GUN_AIM,CHAR_GUN_WALK,CHAR_GUN_BACK,CHAR_GUN_FIRE,CHAR_GUN_RELOAD};
#define CHAR_DIRS 9
#define CHAR_FRAMES 6
#define CHAR_SCALE_DEFAULT 16
#define CHAR_SCALE_MIN 10
#define CHAR_SCALE_MAX 20
static int char_scale_step(int value,int delta){
    value+=delta;
    return value<CHAR_SCALE_MIN?CHAR_SCALE_MIN:value>CHAR_SCALE_MAX?CHAR_SCALE_MAX:value;
}
static void char_draw_transform(float foot_x,float foot_y,float zoom,int scale_steps,float *x,float *y,float *scale){
    *scale=zoom*scale_steps/10.f;
    *x=foot_x-32.f*(*scale);
    *y=foot_y-60.f*(*scale);
}
static int char_direction(float dx,float dy){
    int d=(int)floorf(atan2f(dx,-dy)*1.273239545f+0.5f);
    return (d+8)%8;
}
static int char_clip(const int n[CHAR_STATES][CHAR_DIRS],int state,int dir,int *s,int *d){
    if(state<0||state>=CHAR_STATES||dir<0||dir>=CHAR_DIRS)return 0;
    int fallback=state==CHAR_WINDOW_FULL?CHAR_WINDOW:state==CHAR_FENCE_FULL?CHAR_FENCE:state==CHAR_SLEEP||state==CHAR_SIT_IN||state==CHAR_SIT_OUT?CHAR_SIT:state>=CHAR_DOOR?CHAR_LOOT:state==CHAR_RUN||state==CHAR_SPRINT?CHAR_WALK:(state==CHAR_SNEAK||state==CHAR_LIMP||state==CHAR_AIM_WALK||state==CHAR_AIM_BACK)?CHAR_WALK:CHAR_IDLE;
    int choices[][2]={{state,dir},{state,8},{fallback,dir},{fallback,8},{0,dir},{0,8}};
    for(int i=0;i<6;i++){int a=choices[i][0],b=choices[i][1];if(n[a][b]>0){*s=a;*d=b;return n[a][b];}}
    return 0;
}
static int char_frame_index(int state,int count,float phase){
 if(count<=1)return 0;
 if(state==CHAR_GUN_WALK||state==CHAR_GUN_BACK)return (int)fmodf(fmaxf(0,phase)*6.f*(count>=6?1.5f:1.f),count);
 if(state==CHAR_GUN_AIM)return 0;
 if(state>=CHAR_DOOR||state==CHAR_ATTACK||state==CHAR_WINDOW||state==CHAR_DEATH||state==CHAR_SHOVE||state==CHAR_FENCE||state==CHAR_BAT||state==CHAR_AXE||state==CHAR_STOMP){return (int)fminf(count-1,fmaxf(0,phase)*count);}
 float fps=state==CHAR_SIT?1.f:(state==CHAR_AIM_WALK||state==CHAR_AIM_BACK)?6.f:state>=CHAR_EAT?3.f:state==CHAR_IDLE?2.f:state==CHAR_WALK?8.f:(state==CHAR_SNEAK||state==CHAR_LIMP||state==CHAR_AIM_WALK||state==CHAR_AIM_BACK)?4.f:state==CHAR_SPRINT?14.f:12.f;
 if(count>=6&&(state==CHAR_WALK||state==CHAR_RUN||state==CHAR_SPRINT||state==CHAR_SNEAK||state==CHAR_LIMP||state==CHAR_AIM_WALK||state==CHAR_AIM_BACK))fps*=1.5f;
 return (int)fmodf(fmaxf(0,phase)*fps,count);
}
static int char_active_state(int moving,int running,int sprint,int sneak,int aim,int attack,int shove,int climb,int fence){
 if(climb)return fence?CHAR_FENCE:CHAR_WINDOW;
 if(attack)return shove?CHAR_SHOVE:CHAR_ATTACK;
 if(sneak)return moving?CHAR_SNEAK:CHAR_SNEAK_IDLE;
 if(aim)return CHAR_AIM;
 return moving?(running?(sprint?CHAR_SPRINT:CHAR_RUN):CHAR_WALK):CHAR_IDLE;
}
/* Directional aim can follow the stick, or retain a target to allow backpedaling. */
static int char_aim_state(int moving,int facing,int move_dir){if(!moving)return CHAR_AIM;int d=(move_dir-facing+8)%8;return d>=3&&d<=5?CHAR_AIM_BACK:CHAR_AIM_WALK;}
static int gun_slot(int state,int dir,float phase){static const int start[]={0,1,3,4,6},count[]={1,2,1,2,2};int i=state-CHAR_GUN_AIM;if(i<0||i>=5||dir<0||dir>=8)return -1;int n=count[i],k=i>=3?(int)fminf(n-1,fmaxf(0,phase)*n):(int)fmodf(fmaxf(0,phase)*6,n);return (start[i]+k)*8+dir;}
static int gun_fallback(int state){return state==CHAR_GUN_WALK?CHAR_AIM_WALK:state==CHAR_GUN_BACK?CHAR_AIM_BACK:state==CHAR_GUN_RELOAD?CHAR_LOOT:CHAR_AIM;}
/* Stable appearance seed across local simulation-window shifts and array reorder. */
static unsigned char_actor_style(float home_x,float home_y){unsigned h=(unsigned)(int)floorf(home_x)*0x9e3779b1u^(unsigned)(int)floorf(home_y)*0x85ebca6bu;h^=h>>16;h*=0x7feb352du;return h^(h>>15);}
static int char_look(int female,int jacket,int pack){return !!female*4+!!jacket+!!pack*2;}
#endif
