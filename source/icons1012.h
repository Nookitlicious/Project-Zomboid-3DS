#ifndef PZ_ICONS1012_H
#define PZ_ICONS1012_H
/* Optional original item art tied to the immutable local registry. Startup only,
 * bounded GPU pages; never changes World12's texture cache or streaming. */
#define ICON12_MAX_PAGES 16
#define ICON12_BYTES (256u*256u*2u)
static C3D_Tex icon12_tex[ICON12_MAX_PAGES];
static unsigned short icon12_slots[CAT109_COUNT?CAT109_COUNT:1];
static unsigned icon12_pages;
static void icon12_free(void){for(unsigned i=0;i<icon12_pages;i++)C3D_TexDelete(&icon12_tex[i]);icon12_pages=0;memset(icon12_slots,0,sizeof icon12_slots);}
static int icon12_load(const char *path){
 if(!CAT109_COUNT||icon12_pages)return 0;
 FILE *f=fopen(path,"rb");if(!f)return 0;unsigned char h[48];
 int ok=fread(h,1,sizeof h,f)==sizeof h&&!memcmp(h,"PZIC12\0\0",8)&&!memcmp(h+8,cat109_hash,32)&&w10_u32(h+40)==CAT109_COUNT;
 unsigned n=ok?w10_u32(h+44):0;ok=ok&&n>0&&n<=ICON12_MAX_PAGES;
 for(unsigned i=0;ok&&i<CAT109_COUNT;i++){unsigned char b[2];ok=fread(b,1,2,f)==2;if(ok){icon12_slots[i]=b[0]|(b[1]<<8);ok=icon12_slots[i]<=n*256;}}
 /* Keep at least 6 MiB linear space available to the existing game. Load a
  * prefix only; all remaining entries draw text instead of reading during play. */
 for(unsigned i=0;ok&&i<n;i++){
  if(linearSpaceFree()<6u*1048576u+ICON12_BYTES){ok=fseek(f,(long)((n-i)*(ICON12_BYTES+4)),SEEK_CUR)==0;break;}
  if(!C3D_TexInit(&icon12_tex[i],256,256,GPU_RGBA4)){ok=0;break;}
  icon12_pages++;unsigned char crc[4];ok=fread(icon12_tex[i].data,1,ICON12_BYTES,f)==ICON12_BYTES&&fread(crc,1,4,f)==4&&crc32(0,icon12_tex[i].data,ICON12_BYTES)==w10_u32(crc);
  if(ok){C3D_TexFlush(&icon12_tex[i]);C3D_TexSetFilter(&icon12_tex[i],GPU_NEAREST,GPU_NEAREST);}
 }
 long expected=48L+2L*CAT109_COUNT+(long)n*(ICON12_BYTES+4);ok=ok&&ftell(f)==expected&&fseek(f,0,SEEK_END)==0&&ftell(f)==expected;fclose(f);if(!ok){icon12_free();return 0;}return icon12_pages>0;
}
static int icon12_draw(int id,float x,float y,float z,float scale){
 if(id<ITEMS_BUILTIN||id>=ITEMS)return 0;unsigned slot=icon12_slots[id-ITEMS_BUILTIN];if(!slot)return 0;slot--;unsigned p=slot/256,u=(slot%16)*16,v=((slot%256)/16)*16;if(p>=icon12_pages)return 0;
 Tex3DS_SubTexture uv={.width=16,.height=16,.left=(u+.5f)/256,.right=(u+15.5f)/256,.top=1-(v+.5f)/256,.bottom=1-(v+15.5f)/256};C2D_Image im={&icon12_tex[p],&uv};return C2D_DrawImageAt(im,x,y,z,NULL,scale*2,scale*2);
}
#endif
