#ifndef PZ_MAP1010_H
#define PZ_MAP1010_H
/* Optional actual-game map overview, separate from World12. Bounds and source
 * world fingerprint accompany the pixels; a bad sidecar never affects gameplay. */
static C3D_Tex map1010_tex;
static int map1010_ready,map1010_size,map1010_bounds[4];
static float map1010_zoom=1,map1010_cx=.5f,map1010_cy=.5f;
static int map1010_load(const char *path,const W10Info *w){
 if(map1010_ready)return 1;FILE *f=fopen(path,"rb");if(!f)return 0;
 unsigned char h[44];int ok=fread(h,1,sizeof h,f)==sizeof h&&!memcmp(h,"PZMAP1\0\0",8);
 unsigned size=ok?w10_u32(h+8):0,n=size*size*2;
 ok=ok&&(size==256||size==512)&&w10_u32(h+12)==(unsigned)w->x&&w10_u32(h+16)==(unsigned)w->y&&w10_u32(h+20)==(unsigned)w->pages&&w10_u32(h+24)==w->chunks;
 for(int i=0;ok&&i<4;i++){uint32_t v=w10_u32(h+28+i*4);if(v>W10_MAX_COORD)ok=0;else map1010_bounds[i]=v;}
 ok=ok&&map1010_bounds[0]<map1010_bounds[2]&&map1010_bounds[1]<map1010_bounds[3]&&w->x>=map1010_bounds[0]&&w->x<map1010_bounds[2]&&w->y>=map1010_bounds[1]&&w->y<map1010_bounds[3]&&linearSpaceFree()>=5u*1048576u+n;
 if(!ok||!C3D_TexInit(&map1010_tex,size,size,GPU_RGBA4)){fclose(f);return 0;}
 unsigned char c[4];ok=fread(map1010_tex.data,1,n,f)==n&&fread(c,1,4,f)==4&&w10_u32(c)==crc32(0,map1010_tex.data,n)&&fgetc(f)==EOF&&!ferror(f);fclose(f);
 if(!ok){C3D_TexDelete(&map1010_tex);return 0;}C3D_TexFlush(&map1010_tex);C3D_TexSetFilter(&map1010_tex,GPU_LINEAR,GPU_LINEAR);map1010_size=size;return map1010_ready=1;
}
static void map1010_normal(double x,double y,float *u,float *v){*u=(x-map1010_bounds[0])/(map1010_bounds[2]-map1010_bounds[0]);*v=(y-map1010_bounds[1])/(map1010_bounds[3]-map1010_bounds[1]);}
static void map1010_window(float zoom,float cx,float cy,float *u,float *v,float *span){*span=1.f/zoom;*u=fmaxf(0,fminf(1-*span,cx-*span*.5f));*v=fmaxf(0,fminf(1-*span,cy-*span*.5f));}
static void map1010_draw(float x,float y,float w,float h,float zoom,float cx,float cy,double px,double py,int towns,int selected){
 if(!map1010_ready)return;float side=fminf(w,h);x+=(w-side)*.5f;y+=(h-side)*.5f;w=h=side;float u,v,span;map1010_window(zoom,cx,cy,&u,&v,&span);
 Tex3DS_SubTexture uv={.width=map1010_size,.height=map1010_size,.left=u,.right=u+span,.top=1-v,.bottom=1-v-span};C2D_Image im={&map1010_tex,&uv};C2D_DrawImageAt(im,x,y,.3f,NULL,w/map1010_size,h/map1010_size);
 if(towns){for(int i=0;i<5;i++){if(!spawn1010_available(i))continue;double xx,yy;if(!spawn1010_pick(i,0,&info,&xx,&yy))continue;float a,b;map1010_normal(xx,yy,&a,&b);a=(a-u)/span;b=(b-v)/span;if(a>=0&&a<=1&&b>=0&&b<=1){float r=i==selected?5:3;C2D_DrawRectSolid(x+a*w-r,y+b*h-r,.5f,r*2,r*2,i==selected?C2D_Color32(255,210,50,255):C2D_Color32(160,25,20,255));}}}
 else{float a,b;map1010_normal(px,py,&a,&b);a=(a-u)/span;b=(b-v)/span;if(a>=0&&a<=1&&b>=0&&b<=1){C2D_DrawRectSolid(x+a*w-3,y+b*h-3,.5f,6,6,C2D_Color32(20,20,20,255));C2D_DrawRectSolid(x+a*w-2,y+b*h-2,.6f,4,4,C2D_Color32(240,60,40,255));}}
}
static void map1010_touch(int x,int y,double px,double py){if(y>=188&&y<210){if(x<106)map1010_zoom=fmaxf(1,map1010_zoom*.5f);else if(x>212)map1010_zoom=fminf(8,map1010_zoom*2);else map1010_normal(px,py,&map1010_cx,&map1010_cy);return;}if(x<88||x>=232||y<42||y>=186)return;float u,v,span;map1010_window(map1010_zoom,map1010_cx,map1010_cy,&u,&v,&span);map1010_cx=u+(x-88)/144.f*span;map1010_cy=v+(y-42)/144.f*span;}
#endif
