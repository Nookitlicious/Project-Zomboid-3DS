#ifndef PZ_FRONTEND_INPUT252_H
#define PZ_FRONTEND_INPUT252_H
/* Shared draw/input geometry. D-pad focus and touch hit tests use identical rows. */
#define MENU_ROW_COUNT 7
#define MENU_ROW_Y 32
#define MENU_ROW_STEP 23
#define MENU_ROW_H 22
static int frontend_menu_hit252(int x,int y){if(x<20||x>=300||y<MENU_ROW_Y)return -1;int row=(y-MENU_ROW_Y)/MENU_ROW_STEP;return row<MENU_ROW_COUNT&&(y-MENU_ROW_Y)%MENU_ROW_STEP<MENU_ROW_H?row:-1;}
static int creation_focus_count252(int page){return page==0?8:page==1?JOB_COUNT:page==2?TRAIT_COUNT-1:3;}
static int creation_focus_step252(int page,int focus,int dx,int dy){int n=creation_focus_count252(page);int step=page==1?dx*6+dy:dx+dy;return (focus+step+n)%n;}
static int creation_job_page252(int focus){return focus/6*6;}
static int creation_trait_page252(int focus){return focus/6*6;}
static int creation_job_hit252(int x,int y){if(x<8||x>=164||y<30||y>=180||(y-30)%25>=24)return -1;return (y-30)/25;}
static int creation_trait_row252(int x,int y){if(x<8||x>=312||(x>=156&&x<164)||y<48||y>=186||(y-48)%23>=21)return -1;int row=(y-48)/23;return row<6?row:-1;}
static int appearance25_hit(int x,int y){if(x<8||x>=312)return -1;if(y>=125&&y<147)return x<160?3:4;if(y>=151&&y<173)return 5;if(y>=177&&y<197)return x<160?6:7;return -1;}
static int creation_random_hit11e(int x,int y){return x>=8&&x<312&&y>=103&&y<121;}
static void creation_random11e(int *female,int *outfit,unsigned entropy){unsigned v=entropy;v^=v>>16;v*=0x7feb352du;v^=v>>15;int old=(*female?4:0)|(*outfit&3),next=(old+1+(int)(v%7))&7;*female=next>>2;*outfit=next&3;}
/* Stable IDs are unchanged; order is presentation-only. */
static int trait12_tab;
static int trait12_count(unsigned mask,int tab){int n=0;for(int t=1;t<TRAIT_COUNT;t++)if(tab==2?!!(mask&(1u<<t)):tab==0?trait_cost(t)>0:trait_cost(t)<0)n++;return n;}
static int trait12_at(unsigned mask,int tab,int rank){for(int t=1;t<TRAIT_COUNT;t++)if(tab==2?!!(mask&(1u<<t)):tab==0?trait_cost(t)>0:trait_cost(t)<0){if(rank--==0)return t;}return 0;}
static int trait12_focus(unsigned mask,int focus,int step){int n=trait12_count(mask,trait12_tab);return n?(focus+step+n*2)%n:0;}
static int trait12_hit(int x,int y){if(x<8||x>=312||y<56||y>=176||(y-56)%24>=22)return -1;return (y-56)/24;}
#endif
