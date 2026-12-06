#ifndef PZ_STEREO1012_H
#define PZ_STEREO1012_H
/* Experimental stereo parallax: horizontal disparity from world tile depth,
 * with player at convergence plane. No extra simulation/collection passes. */
static int stereo12_enabled=0;
static float stereo12_eye=0;
static float stereo12_delta(float dx,float dy,float dz){return stereo12_eye*fmaxf(-3.f,fminf(3.f,(dx+dy)*.23f+dz*.85f));}
static float stereo12_strength(float slider,int gameplay,int available,unsigned sprites,unsigned long free_bytes,float fps){
 /* Keep original C2D object capacity: skip extra pass in dense views.
  * Conservative linear memory guard. Hardware timing not yet verified. */
 if(!stereo12_enabled||!gameplay||!available||!isfinite(slider)||slider<=.02f||sprites>1150||free_bytes<4u*1048576u||(fps>0&&fps<22))return 0;
 return fminf(1.f,slider);
}
#endif
