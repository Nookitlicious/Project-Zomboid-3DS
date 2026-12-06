#ifndef PZ_HUD_INPUT_H
#define PZ_HUD_INPUT_H
#include "health_layout.h"
enum {HUD_STATUS,HUD_BAG,HUD_HEALTH,HUD_CRAFT,HUD_OPTIONS,HUD_TABS,HUD_CONTROLS1=HUD_TABS,HUD_CONTROLS2,HUD_CONTROLS3,HUD_AUDIO=25,HUD_PERFORMANCE=31};
static int hud_controls(int tab){return tab>=HUD_CONTROLS1&&tab<=HUD_CONTROLS3;}
static int hud_options(int tab){return tab==HUD_OPTIONS||tab==HUD_AUDIO||tab==HUD_PERFORMANCE||hud_controls(tab);}
enum {ACT_NONE,ACT_STATUS,ACT_BAG,ACT_HEALTH,ACT_CRAFT,ACT_OPTIONS,ACT_FOOD,ACT_WATER,ACT_MED,ACT_WEAPON,ACT_SMALLER,ACT_LARGER,ACT_DZ,ACT_SAVE,ACT_LOAD,ACT_RESTART,ACT_BAT,ACT_AXE,ACT_TAKE_ALL,ACT_NEXT,ACT_CRAFT_BANDAGE,ACT_NEW,ACT_CONTINUE,ACT_TITLE,ACT_PART_PREV=30,ACT_PART_NEXT,ACT_PART_TREAT,ACT_PART_REMOVE,ACT_JACKET,ACT_LOOT0=40,ACT_INV0=50,ACT_INV_NEXT=60,ACT_CONTEXT_USE,ACT_CONTEXT_DROP,ACT_CONTAINER_NEXT,ACT_CANCEL,ACT_STORAGE,ACT_TRANSFER,ACT_SECONDARY,ACT_DEATH_NEW,ACT_DEATH_TITLE,ACT_DEATH_QUIT,ACT_BODY0=100,ACT_CONTROLS=120,ACT_CTRL_PREV,ACT_CTRL_NEXT,ACT_CTRL_BACK,ACT_MAIN_TAB26,ACT_PACK_TAB26,ACT_PERFORMANCE=270,ACT_PERF_TOGGLE,ACT_PERF_BACK,ACT_RENDER_DISTANCE,ACT_SIM_DISTANCE};
enum {ACT_HEALTH_OVERVIEW=440,ACT_HEALTH_TREATMENT=441,ACT_HEALTH_DISINFECT=442,ACT_HEALTH_SPLINT=443};
enum {ACT_INV_EQUIP=450,ACT_INV_INFO,ACT_INV_MODAL_CLOSE,ACT_INV_SLOT0=460,ACT_INV_HOT_PAGE=465,ACT_INV_HOT0=470};
static int hud_health_view,inv_modal;
static unsigned inv_modal_id;
enum {H11B_X=16,H11B_Y=34,H11B_W=70,H11B_H=132};
static int hud_health_body_hit(int x,int y){if(x<H11B_X||x>=H11B_X+H11B_W||y<H11B_Y||y>=H11B_Y+H11B_H)return -1;return health_hit(10+(x-H11B_X)*79/H11B_W,29+(y-H11B_Y)*110/H11B_H);}
static int hud_health_hit(int x,int y){int p=hud_health_body_hit(x,y);if(p>=0)return ACT_BODY0+p;if(x>=4&&x<96&&y>=170&&y<190)return x<50?ACT_PART_PREV:ACT_PART_NEXT;if(x>=104&&x<316&&y>=31&&y<51)return x<210?ACT_HEALTH_OVERVIEW:ACT_HEALTH_TREATMENT;if(!hud_health_view&&x>=105&&x<315&&y>=155&&y<186)return ACT_HEALTH_TREATMENT;if(hud_health_view&&x>=105&&x<315&&y>=99&&y<165){int row=(y-99)/22;return row==0?ACT_PART_TREAT:row==1?ACT_PART_REMOVE:ACT_HEALTH_DISINFECT;}if(hud_health_view&&x>=105&&x<315&&y>=165&&y<187)return ACT_HEALTH_SPLINT;return ACT_NONE;}
static int hud_control_transition(int tab,int action){
 if(tab==HUD_OPTIONS&&action==ACT_CONTROLS)return HUD_CONTROLS1;
 if(!hud_controls(tab))return tab;
 if(action==ACT_CTRL_BACK)return HUD_OPTIONS;
 if(action==ACT_CTRL_PREV&&tab>HUD_CONTROLS1)return tab-1;
 if(action==ACT_CTRL_NEXT&&tab<HUD_CONTROLS3)return tab+1;
 return tab;
}
static int hud_hit(int tab,int x,int y){
 if(x<0||x>=320||y<0||y>=240)return ACT_NONE;
 if(tab==HUD_PERFORMANCE){if(y>=210)return ACT_PERF_BACK;if(y>=162&&y<205)return x<106?ACT_PERF_TOGGLE:x<210?ACT_RENDER_DISTANCE:ACT_SIM_DISTANCE;return ACT_NONE;}
 if(hud_controls(tab)){if(y>=210)return x<96?ACT_CTRL_PREV:x<224?ACT_CTRL_BACK:ACT_CTRL_NEXT;return ACT_NONE;}
 if(y>=194&&y<210&&x>=280)return ACT_CANCEL;
 if(y>=210)return ACT_STATUS+x/64;
 if(tab==HUD_STATUS){if(y>=164&&y<194)return x<106?ACT_FOOD:x<213?ACT_WATER:ACT_MED;if(y>=104&&y<158)return ACT_WEAPON;}
 if(tab==HUD_BAG){if(y>=29&&y<49&&x<156)return x<80?ACT_MAIN_TAB26:ACT_PACK_TAB26;if(y>=171&&y<193&&x>=80&&x<156)return ACT_CONTEXT_DROP;if(y>=194&&y<210&&x<140)return ACT_TRANSFER;if(y>=194&&y<210&&x>=140&&x<280)return ACT_SECONDARY;if(y>=49&&y<149){int row=(y-49)/20;if(x<156)return ACT_INV0+row;if(x>=161)return ACT_LOOT0+row;}if(y>=149&&y<169)return x<156?ACT_INV_NEXT:ACT_CONTAINER_NEXT;if(y>=171&&y<193)return x<78?ACT_CONTEXT_USE:x<156?ACT_CONTEXT_DROP:ACT_TAKE_ALL;}
 if(tab==HUD_HEALTH){int p=health_hit(x,y);if(p>=0)return ACT_BODY0+p;if(y>=125&&y<150&&x>=100)return x<208?ACT_PART_PREV:ACT_PART_NEXT;if(y>=154&&y<188)return x<160?ACT_PART_TREAT:ACT_PART_REMOVE;}
 if(tab==HUD_CRAFT&&y>=110&&y<150)return ACT_CRAFT_BANDAGE;
 if(tab==HUD_OPTIONS){if(y>=32&&y<62)return x<107?ACT_SMALLER:x>=213?ACT_LARGER:ACT_NONE;if(y>=64&&y<94)return ACT_DZ;if(y>=96&&y<126)return x<160?ACT_SAVE:ACT_LOAD;if(y>=128&&y<158)return x<160?ACT_RESTART:ACT_PERFORMANCE;if(y>=165&&y<191){if(x>=8&&x<153)return ACT_TITLE;if(x>=164&&x<316)return ACT_CONTROLS;}}
 return ACT_NONE;
}
static int title_hit(int x,int y){if(x<40||x>=280)return ACT_NONE;return y>=65&&y<105?ACT_NEW:y>=113&&y<153?ACT_CONTINUE:ACT_NONE;}
static int death_hit(int x,int y){if(x<35||x>=285)return ACT_NONE;return y>=50&&y<90?ACT_DEATH_NEW:y>=101&&y<141?ACT_DEATH_TITLE:y>=152&&y<192?ACT_DEATH_QUIT:ACT_NONE;}
#endif
