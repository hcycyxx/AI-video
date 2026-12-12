#include "lens.cpp"
#include "cosmos.h"
#include "shots.h"
int main(int argc,char**argv){
 if(argc<3)return 1;
 int a=atoi(argv[1]),b=atoi(argv[2]),step=argc>3?max(1,atoi(argv[3])):1;
 init();seedSky();Film scene;
 auto before=chrono::steady_clock::now();
 for(int i=a;i<b;i+=step){
  scene.shoot(i/60.f);
  if(argc>4){
   string dest="work/f"+to_string(i)+".ppm";
   ofstream s(dest,ios::binary);s<<"P6\n1920 1080\n255\n";s.write((char*)scene.rgb.data(),N*3);
  } else if(fwrite(scene.rgb.data(),1,N*3,stdout)<N*3)return 3;
  if((i-a+step)%(120*step)==0||i+step>=b){
   auto dt=chrono::duration<float>(chrono::steady_clock::now()-before).count();
   cerr<<i<<" / "<<b<<" • "<<(i-a+step)/step/dt<<" fps"<<endl;
  }
 }
}
