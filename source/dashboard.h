#ifndef PZ_DASHBOARD_H
#define PZ_DASHBOARD_H
/* Logical touch regions are shared by rendering and input. */
enum {HUD_EQUIP=20,HUD_SKILLS,HUD_MAP,HUD_WALK,HUD_CONTEXT,HUD_FIXTURES=26,HUD_MORE,HUD_PROJECT,HUD_GARDEN,HUD_RECIPES,HUD_MOODLES=32,HUD_SHORTCUTS,HUD_VIEW,HUD_CLOCK,HUD_IMPORTED,HUD_SURVIVAL28};
enum {ACT_HOME=150,ACT_EQUIP_PAGE,ACT_SKILLS_PAGE,ACT_MAP_PAGE,ACT_WALK_PAGE,ACT_LIGHT,ACT_EMOTES,ACT_CONTEXT_PAGE,ACT_ZOOM_OUT,ACT_ZOOM_IN,ACT_TIME0,ACT_TIME1,ACT_TIME2,ACT_TIME3,ACT_TIME4,ACT_ROOF,ACT_ALT,ACT_REST,ACT_SHOUT,ACT_HOT0=180,ACT_MAP_TILE=190,ACT_EXIT,ACT_AIM,ACT_ASSIGN,ACT_UNEQUIP,ACT_AUDIO,ACT_VOL0=200,ACT_AUDIO_BACK=203,ACT_SLEEP,ACT_FIX_PAGE,ACT_FIX_WATER,ACT_FIX_REFILL,ACT_FIX_COOK,ACT_FIX_BED,ACT_DISINFECT,ACT_MORE,ACT_RELOAD,ACT_UNLOAD,ACT_BOARD,ACT_UNBOARD,ACT_CURTAIN,ACT_LAMP,ACT_SORT,ACT_MULTI,ACT_PROJECT_PAGE=240,ACT_GARDEN_PAGE,ACT_RECIPES_PAGE,ACT_ORIENT,ACT_WALL,ACT_FENCE,ACT_FLOOR_BUILD,ACT_REMOVE_BUILD,ACT_PLANT,ACT_WATER_PLOT,ACT_HARVEST,ACT_CLEAR_PLOT,ACT_SANDWICH,ACT_TUNA,ACT_SPLINT,ACT_RIP_SHEET,ACT_APPLY_SPLINT,ACT_SEARCH};
enum {ACT_FIX_WASH=490,ACT_SURVIVAL28_PAGE=510,ACT_S28_FORAGE,ACT_S28_FISH,ACT_S28_COLLECTOR,ACT_S28_BOIL,ACT_S28_GEN_PLACE,ACT_S28_GEN_REFUEL,ACT_S28_GEN_SWITCH};
enum {ACT_RECIPE_PICK0=360,ACT_RECIPE_CATEGORY0=370,ACT_RECIPE_EXEC=380,ACT_BUILD_PICK0=390,ACT_BUILD_EXEC=394,ACT_SETTINGS_CAT0=400};
enum {ACT_IMPORTED_PAGE=420,ACT_IMPORTED_PREV,ACT_IMPORTED_NEXT,ACT_IMPORTED_EXEC,ACT_IMPORTED_PICK0=430};
static int imported_page,imported_selected;
static int recipe_category,recipe_selected,build_selected,settings_category;
static const int recipe_actions[]={ACT_SANDWICH,ACT_TUNA,ACT_SPLINT,ACT_RIP_SHEET,ACT_CRAFT_BANDAGE};
static int recipe_visible(int category,int id){return category==0||(category==1&&id<2)||(category==2&&(id==2||id==4))||(category==3&&id==3);}
static int recipe_at(int category,int row){for(int i=0;i<5;i++)if(recipe_visible(category,i)&&row--==0)return i;return -1;}
enum {ACT_MOODLE_PAGE=300,ACT_SHORTCUTS,ACT_VIEW_PAGE,ACT_CLOCK_PAGE,ACT_LAYOUT,ACT_TOUCH_STOMP,ACT_TOUCH_ATTACK,ACT_TOUCH_INTERACT,ACT_MOODLE0=320,ACT_HOT_ASSIGN0=340};
static int dash_layout, dash_moodle_selected=-1,dash_moodle_return=HUD_STATUS;
static const int dashboard_actions[5]={ACT_BAG,ACT_HEALTH,ACT_CRAFT,ACT_MAP_PAGE,ACT_SHORTCUTS};
static const int dash_shortcuts[10]={ACT_EQUIP_PAGE,ACT_SKILLS_PAGE,ACT_WALK_PAGE,ACT_LIGHT,ACT_CONTEXT_PAGE,ACT_FIX_PAGE,ACT_MORE,ACT_VIEW_PAGE,ACT_CLOCK_PAGE,ACT_OPTIONS};
static int dash_nav_page(int tab){return tab==HUD_BAG||tab==HUD_OPTIONS||tab==HUD_HEALTH||tab==HUD_CRAFT||tab==HUD_EQUIP||tab==HUD_SKILLS||tab==HUD_MAP||tab==HUD_PROJECT||tab==HUD_GARDEN||tab==HUD_RECIPES||tab==HUD_IMPORTED;}
static const int dash_nav_actions[]={ACT_HOME,ACT_BAG,ACT_HEALTH,ACT_SKILLS_PAGE,ACT_RECIPES_PAGE,ACT_MAP_PAGE};
static int dash_critical_header(int tab){return tab==HUD_BAG||tab==HUD_HEALTH||tab==HUD_CRAFT||tab==HUD_EQUIP||tab==HUD_SKILLS||tab==HUD_MAP||tab==HUD_WALK||tab==HUD_CONTEXT||tab==HUD_FIXTURES||tab==HUD_MORE||tab==HUD_PROJECT||tab==HUD_GARDEN||tab==HUD_RECIPES||tab==HUD_SHORTCUTS||tab==HUD_VIEW||tab==HUD_CLOCK||tab==HUD_IMPORTED;}
/* Mockup survival geometry; draw and hit regions share constants. */
enum {D11_HOT_X=104,D11_HOT_Y=111,D11_HOT_W=42,D11_HOT_H=47,D11_ACTION_Y=160,D11_ACTION_H=33};
static int dash_top_tabs(int tab){(void)tab;return 0;}
static int dash_moodle_at(const Survival *s,int x,int y){int levels[DASH_MOODLES],n=0;moodle_levels(s,levels);for(int i=0;i<DASH_MOODLES;i++)n+=!!levels[i];int sx=dash_layout==0?234:233,sy=dash_layout==0?47:32,cols=dash_layout==0&&n>6?4:3,dx=cols==4?20:27,dy=dash_layout==0?(cols==4?19:27):23,size=cols==4?14:22;
 if(x<sx||y<sy||(x-sx)/dx>=cols||(x-sx)%dx>=size||(y-sy)%dy>=size)return -1;
 int slot=(y-sy)/dy*cols+(x-sx)/dx;for(int i=0;i<DASH_MOODLES;i++)if(levels[i]&&slot--==0)return i;return -1;}
static int dash_bag_single;
static int dashboard_hit(int tab,int x,int y){
 if(x<0||x>=320||y<0||y>=240)return ACT_NONE;
 if(tab==HUD_PERFORMANCE||hud_controls(tab))return hud_hit(tab,x,y);
 if(tab==HUD_AUDIO){if(y>=210)return ACT_AUDIO_BACK;for(int i=0;i<3;i++)if(y>=44+i*51&&y<73+i*51)return ACT_VOL0+i;return ACT_NONE;}
 if(tab==HUD_BAG&&inv_modal){if(y>=210)return ACT_INV_MODAL_CLOSE;if(inv_modal==1&&x>=104&&x<316&&y>=61&&y<181){int k=(y-61)/24;return k==4?ACT_INV_HOT_PAGE:ACT_INV_SLOT0+k;}if(inv_modal==2&&x>=104&&x<316&&y>=61&&y<181)return ACT_INV_HOT0+(y-61)/24;return ACT_NONE;}
 if(dash_critical_header(tab)&&y<28&&x>=205)return ACT_MOODLE_PAGE;
 if(tab==HUD_STATUS&&dash_layout==0){
  if(y<28)return ACT_CLOCK_PAGE;if(y>=210)return dashboard_actions[x/64];
  if(y>=194)return x>=280?ACT_CANCEL:ACT_NONE;
  if(y>=D11_ACTION_Y&&y<D11_ACTION_Y+D11_ACTION_H)return x>=2&&x<105?ACT_AIM:x>=108&&x<211?ACT_TOUCH_STOMP:x>=214&&x<318?ACT_TOUCH_INTERACT:ACT_NONE;
  if(y>=30&&y<158&&x<101)return ACT_HEALTH;
  if(y>=D11_HOT_Y&&y<D11_HOT_Y+D11_HOT_H&&x>=D11_HOT_X&&x<D11_HOT_X+5*D11_HOT_W)return ACT_HOT0+(x-D11_HOT_X)/D11_HOT_W;
  if(y>=30&&y<109&&x>=230)return ACT_MOODLE_PAGE;if(y>=30&&y<109&&x>=104&&x<227)return ACT_EQUIP_PAGE;return ACT_NONE;
 }
 if(tab==HUD_STATUS){if(y<28)return ACT_CLOCK_PAGE;if(y>=210)return dashboard_actions[x/64];if(y>=160&&y<194)return ACT_HOT0+x/64;if(y>=194)return x>=280?ACT_CANCEL:ACT_NONE;
 if(y>=30&&y<126){if(x>=230)return ACT_MOODLE_PAGE;if(dash_layout==0&&x<88)return ACT_HEALTH;if(dash_layout==2)return ACT_HEALTH;if(dash_layout==1&&y>=78)return x<115?ACT_TOUCH_ATTACK:ACT_TOUCH_STOMP;return ACT_EQUIP_PAGE;}
 if(y>=128&&y<158)return x<80?ACT_AIM:x<160?ACT_TOUCH_STOMP:x<240?ACT_TOUCH_INTERACT:ACT_CONTEXT_PAGE;return ACT_NONE;}
 if(y>=210){if(dash_nav_page(tab))return dash_nav_actions[x*6/320];return ACT_HOME;}
 if(tab==HUD_MOODLES){if(y>=30&&y<138)return ACT_MOODLE0+((y-30)/18)*2+x/160;return ACT_NONE;}
 if(tab==HUD_SHORTCUTS){if(y>=32&&y<207)return dash_shortcuts[((y-32)/35)*2+x/160];return ACT_NONE;}
 if(tab==HUD_CLOCK){if(y>=68&&y<112)return ACT_TIME0+x/64;return ACT_NONE;}
 if(tab==HUD_VIEW){if(y>=34&&y<67)return ACT_LAYOUT;if(y>=76&&y<111)return x<160?ACT_ZOOM_OUT:ACT_ZOOM_IN;if(y>=120&&y<154)return ACT_ROOF;if(y>=164&&y<205)return ACT_PERFORMANCE;return ACT_NONE;}
 if(tab==HUD_PROJECT){if(y>=32&&y<128&&x>=4&&x<190)return ACT_BUILD_PICK0+(y-32)/24;if(y>=134&&y<160&&x<160)return ACT_ORIENT;if(y>=164&&y<206&&x>=200)return ACT_BUILD_EXEC;if(y>=134&&y<160&&x>=160)return ACT_GARDEN_PAGE;if(y>=164&&y<206&&x<90)return ACT_RECIPES_PAGE;return ACT_NONE;}
 if(tab==HUD_SURVIVAL28){if(y>=32&&y<62)return x<160?ACT_S28_FORAGE:ACT_S28_FISH;if(y>=66&&y<96)return x<160?ACT_S28_COLLECTOR:ACT_S28_BOIL;if(y>=100&&y<130)return x<160?ACT_S28_GEN_PLACE:ACT_S28_GEN_REFUEL;if(y>=134&&y<164)return x<160?ACT_S28_GEN_SWITCH:ACT_GARDEN_PAGE;return ACT_NONE;}
 if(tab==HUD_GARDEN){if(y>=76&&y<108)return x<160?ACT_PLANT:ACT_WATER_PLOT;if(y>=112&&y<144)return x<160?ACT_HARVEST:ACT_CLEAR_PLOT;if(y>=176&&y<206)return x<160?ACT_PROJECT_PAGE:ACT_SURVIVAL28_PAGE;return ACT_NONE;}
 if(tab==HUD_IMPORTED){if(y>=32&&y<112)return ACT_IMPORTED_PICK0+(y-32)/20;if(y>=113&&y<136)return x<80?ACT_IMPORTED_PREV:x>=240?ACT_IMPORTED_NEXT:ACT_NONE;if(y>=179&&y<206)return x>=200?ACT_IMPORTED_EXEC:x<100?ACT_RECIPES_PAGE:ACT_NONE;return ACT_NONE;}
 if(tab==HUD_RECIPES||tab==HUD_CRAFT){if(y>=32&&y<128){if(x<82)return ACT_RECIPE_CATEGORY0+(y-32)/24;int row=recipe_at(recipe_category,(y-32)/19);return row<0?ACT_NONE:ACT_RECIPE_PICK0+row;}if(y>=164&&y<206&&x>=216)return ACT_RECIPE_EXEC;if(y>=164&&y<206&&x>=82&&x<216)return ACT_IMPORTED_PAGE;if(y>=164&&y<206&&x<82)return ACT_PROJECT_PAGE;return ACT_NONE;}
 if(tab==HUD_HEALTH){int a=hud_health_hit(x,y);if(y>=194&&y<210&&x>=280)return ACT_CANCEL;return a==ACT_HEALTH_DISINFECT?ACT_DISINFECT:a==ACT_HEALTH_SPLINT?ACT_APPLY_SPLINT:a;}
 if(tab==HUD_MORE){if(y>=32&&y<64)return x<160?ACT_RELOAD:ACT_UNLOAD;if(y>=68&&y<100)return x<160?ACT_BOARD:ACT_UNBOARD;if(y>=104&&y<136)return ACT_CURTAIN;if(y>=140&&y<172)return ACT_LAMP;if(y>=176&&y<206)return x<160?ACT_SORT:ACT_PROJECT_PAGE;return ACT_NONE;}
 if(tab==HUD_FIXTURES){if(y>=32&&y<66)return ACT_FIX_WATER;if(y>=72&&y<106)return ACT_FIX_REFILL;if(y>=110&&y<139)return ACT_FIX_COOK;if(y>=143&&y<172)return x<160?ACT_FIX_BED:ACT_FIX_WASH;return ACT_NONE;}
 if(tab==HUD_CONTEXT){if(y>=32&&y<64)return ACT_ALT;if(y>=68&&y<100)return ACT_SHOUT;if(y>=104&&y<136)return ACT_REST;if(y>=140&&y<172)return x<160?ACT_SLEEP:ACT_AIM;if(y>=176&&y<206)return x<160?ACT_FIX_PAGE:ACT_MORE;return ACT_NONE;}
 if(tab==HUD_EQUIP){if(y>=32&&y<66)return ACT_UNEQUIP;if(y>=72&&y<106)return ACT_JACKET;if(y>=112&&y<146)return ACT_STORAGE;if(y>=152&&y<186)return ACT_BAG;return ACT_NONE;}
 if(tab==HUD_MAP||tab==HUD_WALK)return x>=0&&x<320&&y>=(tab==HUD_MAP?30:42)&&y<(tab==HUD_MAP?210:186)?ACT_MAP_TILE:ACT_NONE;
 if(tab==HUD_SKILLS)return ACT_NONE;
 if(tab==HUD_BAG&&dash_bag_single){if(y>=29&&y<49)return x<160?ACT_MAIN_TAB26:ACT_PACK_TAB26;if(y>=49&&y<129)return ACT_INV0+(y-49)/16;if(y>=129&&y<148)return x<160?ACT_SEARCH:ACT_INV_NEXT;if(y>=149&&y<169)return ACT_NONE;if(y>=171&&y<193)return x>=4&&x<78?ACT_CONTEXT_USE:x>=82&&x<156?ACT_INV_EQUIP:x>=160&&x<234?ACT_CONTEXT_DROP:x>=238&&x<316?ACT_INV_INFO:ACT_NONE;}
 if(tab==HUD_BAG&&y>=171&&y<193)return x>=4&&x<52?ACT_CONTEXT_USE:x>=54&&x<102?ACT_INV_EQUIP:x>=104&&x<154?ACT_CONTEXT_DROP:x>=162&&x<317?ACT_TAKE_ALL:ACT_NONE;
 if(tab==HUD_BAG&&y>=194&&y<210&&x>=140&&x<280)return dash_bag_single?ACT_NONE:ACT_INV_INFO;
 if(tab==HUD_BAG&&y>=129&&y<149)return x<156?ACT_SEARCH:x>=161?ACT_MULTI:ACT_NONE;
 if(tab==HUD_BAG&&y>=49&&y<129){int i=(y-49)/16;return x<156?ACT_INV0+i:x>=161?ACT_LOOT0+i:ACT_NONE;}
 
 if(tab==HUD_OPTIONS){if(y>=32&&y<152&&x<88)return ACT_SETTINGS_CAT0+(y-32)/30;if(x<92)return ACT_NONE;if(settings_category==0){if(y>=32&&y<65)return ACT_SAVE;if(y>=68&&y<101)return ACT_LOAD;if(y>=104&&y<137)return ACT_TITLE;if(y>=140&&y<173)return ACT_EXIT;}else if(settings_category==1){if(y>=32&&y<65)return x<204?ACT_SMALLER:ACT_LARGER;if(y>=68&&y<101)return ACT_PERFORMANCE;}else if(settings_category==2){if(y>=32&&y<65)return ACT_AUDIO;}else if(settings_category==3){if(y>=32&&y<65)return ACT_DZ;if(y>=68&&y<101)return ACT_CONTROLS;}return ACT_NONE;}
 return hud_hit(tab,x,y);
}
static int dashboard_tab(int action,int tab){switch(action){case ACT_MOODLE_PAGE:return HUD_MOODLES;case ACT_SHORTCUTS:return HUD_SHORTCUTS;case ACT_VIEW_PAGE:return HUD_VIEW;case ACT_CLOCK_PAGE:return HUD_CLOCK;case ACT_PERFORMANCE:return HUD_PERFORMANCE;case ACT_PERF_BACK:return HUD_OPTIONS;case ACT_AUDIO:return HUD_AUDIO;case ACT_AUDIO_BACK:return HUD_OPTIONS;case ACT_HOME:return HUD_STATUS;case ACT_FIX_PAGE:return HUD_FIXTURES;case ACT_EQUIP_PAGE:return HUD_EQUIP;case ACT_SKILLS_PAGE:return HUD_SKILLS;case ACT_MAP_PAGE:return HUD_MAP;case ACT_WALK_PAGE:return HUD_WALK;case ACT_CONTEXT_PAGE:return HUD_CONTEXT;default:return tab;}}
#endif
