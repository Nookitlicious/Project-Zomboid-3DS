#ifndef PZ_TUTORIAL30A_H
#define PZ_TUTORIAL30A_H
/* Session-only coaching in an ordinary survivor slot. No save format change. */
enum {T30_WALK,T30_JOG,T30_SNEAK,T30_INTERACT,T30_BAG,T30_LOOT,T30_COMBAT,T30_HEALTH,T30_CRAFT,T30_DONE};
static const char *const t30_title[]={"Move your survivor","Jog","Sneak","Interact","Open inventory","Collect supplies","Practice combat","Check your health","Open crafting","Tutorial complete"};
static const char *const t30_hint[]={"Move with the Circle Pad.","Hold B while moving.","D-pad Up, then move quietly.","Press A near a door, window or container.","Tap Bag on the bottom dashboard.","Take an item from a nearby container.","Press X to attack or shove; R stomps.","Tap Health to inspect your body.","Open Craft to review recipes.","Stay quiet, find shelter and keep supplies."};
static int t30_pending,t30_active,t30_step,t30_interacted,t30_looted;
static float t30_progress;
static void t30_reset(void){t30_pending=t30_active=t30_step=t30_interacted=t30_looted=0;t30_progress=0;}
static void t30_start(void){t30_reset();t30_active=1;}
static void t30_advance(void){if(t30_step<T30_DONE)t30_step++;t30_progress=0;t30_interacted=t30_looted=0;}
static void t30_tick(float dt,int moving,int running,int sneaking,int bag,int attacking,int health,int crafting){
 if(!t30_active||dt<=0)return;
 int pass=0;switch(t30_step){
 case T30_WALK:case T30_JOG:case T30_SNEAK:{int ok=moving&&(t30_step==T30_WALK||(t30_step==T30_JOG?running:sneaking));if(ok)t30_progress+=dt;pass=t30_progress>=.6f;break;}
 case T30_INTERACT:pass=t30_interacted;break;case T30_BAG:pass=bag;break;case T30_LOOT:pass=t30_looted;break;case T30_COMBAT:pass=attacking;break;case T30_HEALTH:pass=health;break;case T30_CRAFT:pass=crafting;break;
 case T30_DONE:t30_progress+=dt;if(t30_progress>=6)t30_reset();return;
 }if(pass)t30_advance();
}
/* Menu page 8 is separate from world creation, and never deletes a slot. */
static int t30_menu_hit(int x,int y){if(x<8||x>=312||y<207||y>=239)return 0;return x<160?-1:1;}
#endif
