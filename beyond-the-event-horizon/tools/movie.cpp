#include "foreground.h"
#include "bridge.h"
using namespace Film;
void render(int n){
 float t=n/60.f;
 double st=omp_get_wtime();fade=expn=1;flash=0;
 if(t<48)opening(t);else middle(t);
 Lab::grade(fade,expn,flash);Type::caption(t);
 if(fwrite(out,3,N,stdout)!=N)exit(3);
 static int first=n;static double begin=st;
 if((n-first)%120==0)fprintf(stderr,"frame %d | %.1fs | last %.0fms | %.1ffps\n",n,t,1000.*(omp_get_wtime()-st),(n-first+1)/(omp_get_wtime()-begin));
}
int main(int argc,char**argv){
 if(argc<2)return 1;
 if(string(argv[1])=="scan"){for(int i=2;i<argc;i++)render(lround(atof(argv[i])*60));return 0;}
 for(int n=atoi(argv[1]);n<atoi(argv[2]);n++)render(n);
}
