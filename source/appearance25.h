#ifndef PZ_APPEARANCE25_H
#define PZ_APPEARANCE25_H
static unsigned appearance25_mask=1;
static const char *appearance25_name(int style){static const char *names[]={"Classic","Custom 1","Custom 2"};return names[style>=0&&style<=2?style:0];}
static int appearance25_available(int style){return style>=0&&style<=2&&(appearance25_mask&(1u<<style));}
static void appearance25_scan(void){appearance25_mask=1;static const int states[]={CHAR_IDLE,CHAR_WALK,CHAR_RUN,CHAR_SNEAK_IDLE,CHAR_SNEAK,CHAR_SPRINT};for(int p=1;p<=2;p++){int ok=1;for(int l=0;l<8&&ok;l++)for(int d=0;d<8&&ok;d++)for(unsigned s=0;s<sizeof states/sizeof *states;s++)if(as12_frame(0,32*p+l,states[s],d,0)<0){ok=0;break;}if(ok)appearance25_mask|=1u<<p;}}
static int appearance25_cycle(int style,int step){for(int i=0;i<3;i++){style=(style+step+3)%3;if(appearance25_available(style))return style;}return 0;}
static int appearance25_look(int base,int style){return base+32*(appearance25_available(style)?style:0);}
/* A cosmetic preset is separate from a survivor save. No item or trait data. */
static int appearance25_preset_write(const char *path,int gender,int outfit,int style){if(gender<0||gender>1||outfit<0||outfit>3||!appearance25_available(style))return 0;char tmp[256],bak[256];if(snprintf(tmp,sizeof tmp,"%s.tmp",path)>=(int)sizeof tmp||snprintf(bak,sizeof bak,"%s.bak",path)>=(int)sizeof bak)return 0;unsigned char v[8]={'P','Z','A','1',gender,outfit,style,0};uint32_t crc=crc32(0,v,sizeof v);FILE *f=fopen(tmp,"wb");if(!f)return 0;int ok=fwrite(v,1,sizeof v,f)==sizeof v&&fwrite(&crc,1,4,f)==4;if(fclose(f))ok=0;if(!ok){remove(tmp);return 0;}f=fopen(path,"rb");if(f){fclose(f);remove(bak);if(rename(path,bak)){remove(tmp);return 0;}}if(rename(tmp,path)){rename(bak,path);remove(tmp);return 0;}return 1;}
static int appearance25_preset_read(const char *path,int *gender,int *outfit,int *style){unsigned char v[8];uint32_t crc;FILE *f=fopen(path,"rb");if(!f)return 0;int ok=fread(v,1,sizeof v,f)==sizeof v&&fread(&crc,1,4,f)==4&&fgetc(f)==EOF&&!ferror(f);fclose(f);if(!ok||memcmp(v,"PZA1",4)||v[4]>1||v[5]>3||v[7]||!appearance25_available(v[6])||crc!=crc32(0,v,sizeof v))return 0;*gender=v[4];*outfit=v[5];*style=v[6];return 1;}
#endif
