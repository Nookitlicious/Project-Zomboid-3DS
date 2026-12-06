#ifndef PZ_AUDIO_H
#define PZ_AUDIO_H
#include <math.h>
/* Music and ambience stream on dedicated channels; only effects are preloaded. */
enum {SND_STEP,SND_STEP2,SND_INDOOR,SND_DOOROPEN,SND_DOORCLOSE,SND_SMASH,SND_SWING,SND_HIT,SND_ZOMBIE,SND_DEATHFX,SND_GRASS,SND_WOOD,SND_WINDOWOPEN,SND_WINDOWCLOSE,SND_EAT,SND_DRINK,SND_BAG,SND_RIP,SND_BREATH,SND_STAIRS,SND_ZOMBIE2,SND_GUN,SND_HAMMER,SND_RELOAD,SND_MENUCLICK,SND_GRASSRUN,SND_WOODRUN,SND_INDOORRUN,SND_FILLWATER,SND_GRAVEL,SND_GRAVELRUN,SND_FORAGE,SND_FISH,SND_BOIL,SND_GENERATOR,SND_PLANT,SND_BANDAGE,SND_CRAFT,SND_COUNT};
#define AUDIO_EFFECT_LIMIT 1600000u
#define STREAM_BYTES 16384u
static struct {void *data;size_t bytes;} audio_clips[SND_COUNT][4];
static unsigned audio_variants[SND_COUNT],audio_counter[SND_COUNT];static int audio_modern_count;
static ndspWaveBuf audio_buffers[4];static int audio_ready,audio_effect_count,audio_buffer_count,audio_menu_present;static unsigned long audio_result;
static char audio_root[128];
static float audio_fade[2]={1.f,1.f};
static int audio_volume[3]={75,75,65}; /* music, effects, ambience */
static void audio_apply_volume(void){if(!audio_ready)return;for(int ch=0;ch<6;ch++){int i=ch==4?0:ch==5?2:1;float v=audio_volume[i]*.01f*(ch>=4?audio_fade[ch-4]:1.f);float mix[12]={v,v};ndspChnSetMix(ch,mix);}}
static void audio_set_volume(int i,int v){if(i<0||i>2)return;__atomic_store_n(&audio_volume[i],v<0?0:v>100?100:v,__ATOMIC_RELEASE);if(i==1&&audio_ready){float gain=audio_volume[1]*.01f,mix[12]={gain,gain};for(int ch=0;ch<4;ch++)ndspChnSetMix(ch,mix);}}
static struct AudioStream {FILE *file;void *data[3];ndspWaveBuf buf[3];int active,eof,loop,next,frame_bytes;char name[24];} audio_streams[2];
static void audio_channel(int ch,float vol){ndspChnReset(ch);ndspChnSetInterp(ch,NDSP_INTERP_LINEAR);ndspChnSetRate(ch,22050.f);ndspChnSetFormat(ch,NDSP_FORMAT_MONO_PCM16);float mix[12]={vol,vol};ndspChnSetMix(ch,mix);}
static const char *const audio_names[]={"step","step2","indoor","dooropen","doorclose","smash","swing","hit","zombie","deathfx","grass","wood","windowopen","windowclose","eat","drink","bag","rip","breath","stairs","zombie2","gun","hammer","reload","menuclick","grassrun","woodrun","indoorrun","fillwater","gravel","gravelrun","forage","fish","boil","generator","plant","bandage","craft"};
_Static_assert(sizeof audio_names/sizeof *audio_names==SND_COUNT,"Audio name table");
static int audio28_count;
static FILE *audio_modern_open(const char *name,const char *ext){char p[192];snprintf(p,sizeof p,"%smodern28/%s%s",audio_root,name,ext);FILE *f=fopen(p,"rb");if(!f){snprintf(p,sizeof p,"%smodern262b/%s%s",audio_root,name,ext);f=fopen(p,"rb");}return f;}
static int audio_load_clip(int id,int variant,const char *path,size_t *total){FILE *f=fopen(path,"rb");if(!f)return 0;fseek(f,0,SEEK_END);long n=ftell(f);rewind(f);int ok=0;if(n>0&&n<=176400&&!(n&1)&&*total+(size_t)n<=AUDIO_EFFECT_LIMIT&&linearSpaceFree()>=5u*1048576u+(size_t)n){void *v=linearAlloc(n);if(v){if(fread(v,1,n,f)==(size_t)n){audio_clips[id][variant].data=v;audio_clips[id][variant].bytes=n;*total+=n;DSP_FlushDataCache(v,n);ok=1;}else linearFree(v);}}fclose(f);return ok;}
static void audio_init(const char *root){int result=ndspInit();audio_result=(unsigned long)(unsigned int)result;char path[192];snprintf(path,sizeof path,"%smenu.pcm",root);FILE *menu=fopen(path,"rb");if(menu){audio_menu_present=1;fclose(menu);}if(R_FAILED(result))return;audio_ready=1;snprintf(audio_root,sizeof audio_root,"%s",root);ndspSetOutputMode(NDSP_OUTPUT_STEREO);size_t total=0;
 for(int i=0;i<6;i++)audio_channel(i,i==4?.48f:i==5?.32f:.65f);audio_apply_volume();for(int i=0;i<2;i++)for(int j=0;j<3;j++){audio_streams[i].data[j]=linearAlloc(STREAM_BYTES);if(audio_streams[i].data[j])audio_buffer_count++;}
 for(int i=0;i<SND_COUNT;i++){snprintf(path,sizeof path,"%smodern28/%s.pcm",root,audio_names[i]);if(audio_load_clip(i,0,path,&total)){audio28_count++;audio_modern_count++;audio_variants[i]=1;}else{snprintf(path,sizeof path,"%smodern262b/%s.pcm",root,audio_names[i]);if(audio_load_clip(i,0,path,&total)){audio_modern_count++;audio_variants[i]=1;}else{snprintf(path,sizeof path,"%s%s.pcm",root,audio_names[i]);if(audio_load_clip(i,0,path,&total))audio_variants[i]=1;}}audio_effect_count+=!!audio_variants[i];}
 /* All primary sounds first. Variants never displace another primary or exceed the old budget. */
 for(int v=1;v<4;v++)for(int i=0;i<SND_COUNT;i++)if(audio_variants[i]==(unsigned)v){snprintf(path,sizeof path,"%smodern28/%s_%d.pcm",root,audio_names[i],v+1);if(!audio_load_clip(i,v,path,&total)){snprintf(path,sizeof path,"%smodern262b/%s_%d.pcm",root,audio_names[i],v+1);if(!audio_load_clip(i,v,path,&total))continue;}audio_variants[i]=v+1;}}
static int audio_fallback(int id){switch(id){case SND_GRASSRUN:return SND_GRASS;case SND_WOODRUN:return SND_WOOD;case SND_INDOORRUN:return SND_INDOOR;case SND_FILLWATER:return SND_DRINK;case SND_GRAVEL:case SND_GRAVELRUN:return SND_STEP;case SND_FORAGE:return SND_GRASS;case SND_FISH:case SND_BOIL:return SND_FILLWATER;case SND_GENERATOR:return SND_DOOROPEN;case SND_PLANT:case SND_CRAFT:return SND_HAMMER;case SND_BANDAGE:return SND_RIP;default:return id;}}
static void audio_position_mix(float dx,float dy,int blocked,float volume,float *left,float *right){float d=sqrtf(dx*dx+dy*dy),pan=fmaxf(-1.f,fminf(1.f,(dx-dy)/6.f)),gain=volume*fmaxf(0.f,1.f-d/12.f)*(blocked?.45f:1.f);*left=gain*(pan>0?1.f-pan*.80f:1.f);*right=gain*(pan<0?1.f+pan*.80f:1.f);}
static void audio_play(int id,int channel){if(!audio_ready||id<0||id>=SND_COUNT||channel<0||channel>=4)return;for(int i=0;i<3&&!audio_variants[id];i++){int next=audio_fallback(id);if(next==id)break;id=next;}if(!audio_variants[id])return;unsigned v=audio_counter[id]++%audio_variants[id];float gain=audio_volume[1]*.01f,mix[12]={gain,gain};ndspChnSetMix(channel,mix);ndspChnWaveBufClear(channel);ndspWaveBuf *b=&audio_buffers[channel];memset(b,0,sizeof *b);b->data_vaddr=audio_clips[id][v].data;b->nsamples=audio_clips[id][v].bytes/2;ndspChnWaveBufAdd(channel,b);}
static void audio_play_at(int id,int channel,float dx,float dy,int blocked){if(!audio_ready||channel<0||channel>=4||id<0||id>=SND_COUNT)return;if(!audio_variants[id]&&!audio_variants[audio_fallback(id)])return;if(dx*dx+dy*dy>=144.f)return;audio_play(id,channel);float mix[12]={0};audio_position_mix(dx,dy,blocked,audio_volume[1]*.01f,&mix[0],&mix[1]);ndspChnSetMix(channel,mix);}
static void audio_stop(int ch){if(audio_ready)ndspChnWaveBufClear(ch);}
static void audio_stream_stop(int i){if(!audio_ready||i<0||i>1)return;struct AudioStream *s=&audio_streams[i];ndspChnWaveBufClear(i+4);if(s->file)fclose(s->file);s->file=NULL;s->active=s->eof=s->next=0;s->name[0]=0;memset(s->buf,0,sizeof s->buf);}
static void audio_stream_set(int i,const char *name,int loop){if(!audio_ready||i<0||i>1)return;struct AudioStream *s=&audio_streams[i];if(!strcmp(s->name,name))return;audio_stream_stop(i);snprintf(s->name,sizeof s->name,"%s",name);if(!*name)return;for(int j=0;j<3;j++)if(!s->data[j])return;char p[192];s->file=audio_modern_open(name,".stereo");s->frame_bytes=4;if(s->file){ndspChnSetFormat(i+4,NDSP_FORMAT_STEREO_PCM16);ndspChnSetRate(i+4,32000.f);}else{snprintf(p,sizeof p,"%s%s.pcm",audio_root,name);s->file=fopen(p,"rb");s->frame_bytes=2;ndspChnSetFormat(i+4,NDSP_FORMAT_MONO_PCM16);ndspChnSetRate(i+4,22050.f);}if(!s->file)return;s->active=1;s->loop=loop;}
static void audio_pump(void){if(!audio_ready)return;for(int i=0;i<2;i++){struct AudioStream *s=&audio_streams[i];if(!s->active)continue;int queued=0;for(int j=0;j<3;j++)if(s->buf[j].status==NDSP_WBUF_QUEUED||s->buf[j].status==NDSP_WBUF_PLAYING)queued++;for(int j=0;j<3;j++){int k=s->next;ndspWaveBuf *b=&s->buf[k];if(b->status==NDSP_WBUF_QUEUED||b->status==NDSP_WBUF_PLAYING||s->eof)break;size_t n=fread(s->data[k],1,STREAM_BYTES,s->file);if(s->loop&&!ferror(s->file)&&n<STREAM_BYTES){rewind(s->file);size_t extra=fread((unsigned char*)s->data[k]+n,1,STREAM_BYTES-n,s->file);n+=extra;}n-=n%(size_t)s->frame_bytes;if(!n){s->eof=1;continue;}DSP_FlushDataCache(s->data[k],n);memset(b,0,sizeof *b);b->data_vaddr=s->data[k];b->nsamples=n/s->frame_bytes;ndspChnWaveBufAdd(i+4,b);s->next=(k+1)%3;queued++;}if(s->eof&&!queued){fclose(s->file);s->file=NULL;s->active=0;}}}
/* Music changes on title/death entry, never on survivor respawn while the
 * death track is still playing. Gameplay advances only at natural EOF. */
static const char *const music_playlist[]={"music","music02","music03","music04","music05","music06","music07","music08"};
static int music_scene=-1,music_index=0,music_failed=0;
static void music_next(void){
    for(unsigned j=0;j<sizeof music_playlist/sizeof *music_playlist;j++){
        const char *name=music_playlist[music_index];
        music_index=(music_index+1)%(sizeof music_playlist/sizeof *music_playlist);
        audio_stream_stop(0);audio_stream_set(0,name,0);
        if(audio_streams[0].active){music_failed=0;return;}
    }
    music_failed=1;
}
static void audio_music_update(int title,int dead){
    if(!audio_ready)return;
    int scene=title?0:dead?2:1,previous=music_scene;music_scene=scene;
    struct AudioStream *s=&audio_streams[0];
    if(scene==0){if(previous!=0){audio_stream_set(0,"menu",1);if(!s->active)audio_stream_set(0,"music",1);}return;}
    if(scene==2){if(previous!=2&&!(s->active&&!strcmp(s->name,"death"))){audio_stream_stop(0);audio_stream_set(0,"death",0);}return;}
    if(previous==0||previous<0){music_failed=0;music_next();return;}
    /* Allow death music to complete even if a new survivor starts. */
    if(!s->active&&!music_failed)music_next();
}
static void audio_fade_set(int i,float gain){audio_fade[i]=fmaxf(0.f,fminf(1.f,gain));float v=audio_fade[i]*__atomic_load_n(&audio_volume[i?2:0],__ATOMIC_ACQUIRE)*.01f,mix[12]={v,v};if(audio_ready)ndspChnSetMix(i+4,mix);}
/* Fade the existing stream before switching rather than allocating extra DSP
 * voices or large overlapping buffers. Natural EOF still advances the list. */
static void audio_music_tick(int title,int dead,int danger,float dt){
 static float hold;static int combat,combat_present=-1;
 if(!audio_ready)return;int scene=title?0:dead?2:1;struct AudioStream *s=&audio_streams[0];
 if(combat_present<0){char p[192];FILE *f=audio_modern_open("combat",".stereo");combat_present=f!=NULL;if(f)fclose(f);}
 if(scene!=1)hold=0;else{hold+=danger?dt:-dt*.4f;hold=fmaxf(0,fminf(6,hold));}
 int want_combat=scene==1&&combat_present&&(combat?hold>0:hold>=3.f);
 int death_continuity=scene==1&&s->active&&!strcmp(s->name,"death");
 int change=!death_continuity&&(scene!=music_scene||(scene==1&&want_combat!=combat));
 if(change&&s->active&&audio_fade[0]>0.f){audio_fade_set(0,audio_fade[0]-dt*2.5f);return;}
 if(change){int prev=music_scene;audio_music_update(title,dead);if(scene==1&&want_combat){audio_stream_stop(0);audio_stream_set(0,"combat",1);combat=s->active;}else{if(scene==1&&combat&&prev==1)music_next();combat=0;}audio_fade_set(0,0);}
 else {int active=s->active;audio_music_update(title,dead);if(!active&&s->active)audio_fade_set(0,0);else audio_fade_set(0,audio_fade[0]+dt*2.f);}
}
static void audio_ambience_tick(const char *name,float dt){if(!audio_ready)return;struct AudioStream *s=&audio_streams[1];if(strcmp(s->name,name)){if(s->active&&audio_fade[1]>0){audio_fade_set(1,audio_fade[1]-dt*2.f);return;}audio_stream_set(1,name,1);audio_fade_set(1,0);}else audio_fade_set(1,audio_fade[1]+dt*1.5f);}
static void audio_free(void){if(!audio_ready)return;for(int i=0;i<2;i++)audio_stream_stop(i);for(int i=0;i<4;i++)ndspChnWaveBufClear(i);ndspExit();for(int i=0;i<SND_COUNT;i++)for(int v=0;v<4;v++)if(audio_clips[i][v].data)linearFree(audio_clips[i][v].data);for(int i=0;i<2;i++)for(int j=0;j<3;j++)if(audio_streams[i].data[j])linearFree(audio_streams[i].data[j]);audio_ready=0;}
#endif
