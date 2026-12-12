#include "flight.cpp"
#include "sky.cpp"
void Frame::render(int f,bool cover){
 idx=f;t=idx/60.f;fill(depth.begin(),depth.end(),0);
 if(cover){this->cover();post(1.f);return;}
 if(t<5)iris();else if(t<10)quill();else if(t<30)motion();else if(t<50)sky();else afterglow();
 post(1.f);}
#include "tail.cpp"
