#include "finale.h"
namespace Film{
void middle(float t){
 if(t<63.74f)cockpit(t);
 else if(t<78.22f)spectro(t);
 else if(t<91.6f)pulses(t);
 else if(t<102.6f)routes(t);
 else if(t<108.5f){
  float u=(t-102.6f)/5.9f;
  Space::draw({1240-130*u,539-15*u,252+33*u,.072f,.06f-.16f*u,1886-244*u,2073-76*u,.99f,.88f,.72f},t);
  Model::draw(1,{{.49f-.31f*u,.86f-.11f*u,1.416f+.107f*u},{.07f-.042f*u,.09f,1.36f},1456-272*u,963,533,.02f-.061f*u},t,1.11f,-.31f*sm(104.49,106.91,t));
 }else finale(t);
}
}
