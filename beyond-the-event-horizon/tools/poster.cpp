#include "foreground.h"
using namespace Film;
int main(){
 Lens z{1485,431,267,.117f,.182f,2211,1803,1.16f,.74f,.96f};
 Space::draw(z,22.3f);
 pairStars(z,21.6f,21.6f,.75f,0);
 Model::draw(0,{{-15,-23,7.4},{0,0,0},1630,691,747,.19f},22.f,1.45f);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  float a=sm(1210,929,x)*sm(573,391,y);
  frame[x+y*W]=mix(frame[x+y*W],C{7,14,22},a*.872f);
 }
 Type::print(53,563,258,1,C{338,328,294});
 Type::print(54,548,405,1,C{238,223,195});
 Type::print(55,346,99,1,C{193,224,244});
 Type::print(56,757,99,1,C{195,229,245});
 line(598,99,653,99,amber*1.15f);line(134,361,958,361,amber*.91f);
 flare(151,361,2.1f,amber*.76f);
 Lab::grade(1,1.04f);fwrite(out,3,N,stdout);
}
