#ifndef PZ_CATALOG109_H
#define PZ_CATALOG109_H
#include <stdio.h>
#include <stdint.h>
#include <string.h>
typedef struct {const char *name;float weight,hunger,thirst;unsigned char usable,edible;} Cat109Item;
#if defined(__has_include)
# if __has_include("catalog109_generated.h")
#  include "catalog109_generated.h"
# endif
#endif
#ifndef CAT109_COUNT
#define CAT109_COUNT 0
static const Cat109Item cat109[1]={{"",0,0,0,0,0}};
static const unsigned short cat109_bucket[1]={0},cat109_bucket_len[6]={0},cat109_bucket_start[6]={0};
static const unsigned char cat109_hash[32]={0};
#endif
static int cat109_write(FILE *f,int version){return (version<5||version==6)||fwrite(cat109_hash,1,32,f)==32;}
static int cat109_read(FILE *f,int version){if(version<5||version==6)return 1;unsigned char hash[32];return CAT109_COUNT&&fread(hash,1,32,f)==32&&!memcmp(hash,cat109_hash,32)&&(version>=7||(fgetc(f)==EOF&&!ferror(f)));}
#endif
