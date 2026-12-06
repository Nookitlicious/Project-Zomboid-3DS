#ifndef PZ_BACKGROUND1011_H
#define PZ_BACKGROUND1011_H
/* Existing IDs and save bit positions remain unchanged. Effects are adapted to
 * the eight supported skills, not a complete PC trait simulation. */
#define JOB_COUNT 22
#define TRAIT_COUNT 32
static const char *const job1011_names[]={"Unemployed","Carpenter","Police Officer","Farmer","Doctor","Chef","Mechanic","Veteran","Lumberjack","Nurse","Fire Officer","Park Ranger","Construction Worker","Security Guard","Burglar","Repairman","Fisherman","Fitness Instructor","Burger Flipper","Electrician","Engineer","Metalworker"};
static const int job1011_points[]={8,2,-4,2,2,-4,-4,0,-2,2,0,-4,-2,-2,-6,-4,-2,-6,2,-4,-4,-6};
static const char *const trait1011_names[]={"None","Fit","Fast Learner","Unfit","Slow Learner","Outdoorsman","Strong","Weak","Low Thirst","High Thirst","Light Eater","Hearty Appetite","Wakeful","Sleepyhead","Fast Healer","Slow Healer","Dextrous","All Thumbs","Inconspicuous","Conspicuous","Short Sighted","Eagle Eyed","First Aider","Cook","Gardener","Handy","Athletic","Out of Shape","Stout","Feeble","Graceful","Clumsy"};
static const char *const trait1011_effects[]={"","Fitness / stamina","+30% XP gain","Slower / more exertion","-25% XP gain","Rain protection / farming","Melee bonus","Reduced melee damage","Less water needed","More water needed","Less food needed","More food needed","Slower fatigue buildup","Faster fatigue buildup","Faster injury recovery","Slower injury recovery","Faster item transfers","Slower item transfers","Less zombie notice","More zombie notice","Reduced sight range","Larger sight range","Starting first aid XP","Starting cooking XP","Starting farming XP","Starting carpentry XP","Lower running fatigue / faster movement","Higher running fatigue / slower movement","Improved melee / knockback","Reduced melee / knockback","Reduced movement noise","Increased movement noise"};
static const int trait1011_costs[]={0,6,6,-6,-6,2,10,-10,6,-6,4,-4,2,-4,6,-6,2,-2,4,-4,-2,6,4,6,4,8,10,-6,6,-6,4,-2},trait1011_conflict[]={0,3,4,1,2,0,7,6,9,8,11,10,13,12,15,14,17,16,19,18,21,20,0,0,0,0,27,26,29,28,31,30};
static int trait1011_valid(unsigned mask){if(mask&1u)return 0;unsigned fitness=mask&((1u<<1)|(1u<<3)|(1u<<26)|(1u<<27));unsigned strength=mask&((1u<<6)|(1u<<7)|(1u<<28)|(1u<<29));if((fitness&(fitness-1))||(strength&(strength-1)))return 0;for(int t=1;t<TRAIT_COUNT;t++)if((mask&(1u<<t))&&trait1011_conflict[t]&&(mask&(1u<<trait1011_conflict[t])))return 0;return 1;}
#endif
