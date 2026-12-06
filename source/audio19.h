#ifndef PZ_AUDIO19_H
#define PZ_AUDIO19_H
/* Stream channels 4/5 are exclusively controlled by this worker until join.
 * Main thread retains preloaded sound effect channels 0..3. */
static Thread audio19_thread;
static unsigned audio19_flags,audio19_quit;
static void audio19_publish(int title,int dead,int danger,int ambience){
 unsigned flags=!!title|(!!dead<<1)|(!!danger<<2)|((unsigned)ambience<<3);
 __atomic_store_n(&audio19_flags,flags,__ATOMIC_RELEASE);
}
static void audio19_fn(void *unused){(void)unused;static const char *names[]={"","inside","day","night","rain","raininside"};int rain[2]={0};char p[192];for(int i=0;i<2;i++){FILE *f=audio_modern_open(names[i+4],".stereo");if(f){rain[i]=1;fclose(f);}}u64 last=osGetTime();
 while(!__atomic_load_n(&audio19_quit,__ATOMIC_ACQUIRE)){
  unsigned f=__atomic_load_n(&audio19_flags,__ATOMIC_ACQUIRE);u64 now=osGetTime();float dt=fminf(.15f,(now-last)*.001f);last=now;
  if(__atomic_load_n(&audio_volume[0],__ATOMIC_ACQUIRE)>0)audio_music_tick(f&1,!!(f&2),!!(f&4),dt);else{if(audio_streams[0].active||audio_streams[0].name[0])audio_stream_stop(0);music_scene=-1;music_failed=0;}
  unsigned scene=(f>>3)&7;if(scene>5)scene=0;if(scene==4&&!rain[0])scene=2;if(scene==5&&!rain[1])scene=1;audio_ambience_tick(__atomic_load_n(&audio_volume[2],__ATOMIC_ACQUIRE)>0?names[scene]:"",dt);audio_pump();
  audio_fade_set(0,audio_fade[0]);audio_fade_set(1,audio_fade[1]);svcSleepThread(25000000LL);
 }
}
static void audio19_start(void){if(!audio_ready)return;__atomic_store_n(&audio19_quit,0,__ATOMIC_RELEASE);audio19_publish(1,0,0,0);audio19_thread=threadCreate(audio19_fn,NULL,32*1024,0x34,0,false);}
static void audio19_stop(void){if(!audio19_thread)return;__atomic_store_n(&audio19_quit,1,__ATOMIC_RELEASE);threadJoin(audio19_thread,UINT64_MAX);threadFree(audio19_thread);audio19_thread=NULL;}
#endif
