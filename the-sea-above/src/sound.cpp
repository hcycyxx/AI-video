// THE SEA ABOVE / constructive orchestration. No samples or external engines.
#include <bits/stdc++.h>
using namespace std;
using u32=uint32_t;
const int SR=48000,N=120*SR,K=1<<16;
constexpr double tau=2*M_PI;
float tab[K+2];
inline double s(double turns){double x=turns*K;int i=floor(x),j=i&(K-1);return tab[j]+(tab[j+1]-tab[j])*(x-i);}
inline double sat(double t){return max(0.,min(1.,t));}
inline double smooth(double x){x=sat(x);return x*x*(3-2*x);}
inline double env(double t,double d,double a=0.012,double r=.08){return smooth(t/a)*(1-smooth((t-d)/r));}
inline double bell(double t,double a,double b){return exp(-t/b)*smooth(t/a);}
struct Noise{
 u32 u=9535;
 double get(){u^=u<<13;u^=u>>17;u^=u<<5;return int32_t(u)*4.656612873e-10;}
};
struct Filt{
 double q=0,w=0;
 double lp(double input,double f){double g=min(.999,6.28*f/SR);return q+=g*(input-q);}
 double bp(double input,double f,double width){
   double g=2*s(f*.5/SR);
   q+=g*w;double r=input-q-width*w;
   w+=g*r;return w;
 }
};
struct Sample{float l=0,r=0,rl=0,rr=0,el=0,er=0,dl=0,dr=0,key=0;};
vector<Sample>M(N);
vector<string> kinds={"glass","felt","harp","strike","vox","reed","pad","bow","bass","strings","blade","kick","snare","tom","hat","clap","surf","wave","bloom","tick","sing","invert"};
double gaus(double x){return exp(-x*x);}
void instrument(string name,double start,double note,double duration,double volume,double pan,double wet,double echo,int art,int id){
 int type=find(kinds.begin(),kinds.end(),name)-kinds.begin();
 if(type==kinds.size()){cerr<<"Bad type "<<name<<"\n";exit(5);}
 double f=440*exp2((note-69)/12.),d=duration;
 double intensity=(start<8?.69:start<24?.77:start<32?.88:start<56?1.:start<64?.70:start<72?.785:start<80?.94:start<96?1.02:start<112?1.09:.83);
 if(type==16||type==17||type==20||type==21)intensity=1.;
 if(type==1)volume*=.87;
 if(type==0||type==2)volume*=1.16;
 if(type==4)volume*=1.13;
 if(type==7||type==6)volume*=.84;
 if(type==8)volume*=(art==0?.69:.90);
 if(type==12)volume*=1.05;
 if(type==14)volume*=.85;
 if(type==18)volume*=.69;
 if(type==20)volume*=.55;
 if(type==21)volume*=.68;
 volume*=intensity;
 double L=sqrt((1-pan)*.5)*volume,R=sqrt((1+pan)*.5)*volume;
 Noise n{5437u+u32(id)*436417u};
 Filt a,b,c,flt,z1,z2;
 double phase=0,phaseB=0,phaseC=0,vib=4.5+.5*n.get(),p0=.5+.5*n.get();
 double A[4][42]={};
 int maxH=min(40,int(12000/f));
 // Smoothly morph four vocal-tract shapes per singer.
 if(type==4)for(int m=0;m<4;m++){
    double norm=0;
    for(int h=1;h<=maxH;h++){
       double F=f*h,form=(note>69)?1.08:1;
       double formants[][3]={{370,880,2420},{850,1320,2780},{500,2060,2660},{440,1120,2730}};
       double v=0;
       for(int j=0;j<3;j++)v+=gaus((F/form-formants[m][j])/(j==0?238.:j==1?263.:346.))*(j==0?1.75:j==1?.70:.48);
       double amp=(.09+v)*pow(h,-.88);if(h==1)amp+=.68;
       A[m][h]=amp;norm+=amp*amp;
    }
    for(int h=1;h<=maxH;h++)A[m][h]/=sqrt(norm);
 }
 int startSample=int(start*SR+.5);
 double tail;
 switch(type){case 0:tail=2.9;break;case 1:tail=1.8;break;case 2:tail=.57;break;case 6:tail=.68;break;
 case 16:case 17:case 18:case 21:tail=.01;break;default:tail=.45;}
 int cnt=min(N-startSample,int((d+tail)*SR));
 bool drum=(type>=11&&type<=15)||type==18||type==19;
 for(int i=0;i<cnt;i++){
   double t=i*1./SR,x=f*t,u=t/d,y=0,side=0;
   double noise=n.get();
   switch(type){
    case 0:{// glasses: shell, two split modes and the sound of contact
        y=(.87*s(x+.055*s(x*2.04)*exp(-24*t))+.19*s(2.002*x)*exp(-3.25*t)+.21*s(3.945*x)*exp(-3.7*t)+.18*s(2.711*x)*exp(-3.96*t)+.09*s(6.8*x)*exp(-9*t))*bell(t,.004,.72);
        y+=.038*noise*bell(t,.0003,.011);side=.17*(s(1.004*x)-s(.998*x))*bell(t,.012,.5);break;}
    case 1:{// felted, slightly stretched trichord
        double shell=0;
        for(int j=1;j<=9;j++){
          double m=x*j*sqrt(1+.000215*j*j);
          double local=.84*s(m)+.33*s(m*.99917+.022)+.31*s(m*1.0014-.029);
          shell+=local*exp(-t*(.57+.12*j*j))*pow(j,-.96)*(j%3==0?.73:1);
        }
        y=.82*shell*smooth(t/.002)*(1-.79*smooth((t-d)/.28));
        y+=.12*bell(t,.001,.016)*a.bp(noise,1820,.7);
        side=.21*(s(1.001*x)-s(.999*x))*bell(t,.01,.63);break;}
    case 2: case 3:{
        double bdy=.85*s(x+.021*exp(-33*t)*s(x*1.99))+.45*s(2.002*x)*exp(-7*t)+.21*s(3.005*x)*exp(-11*t)+.27*s(4.001*x)*exp(-17*t)+.22*s(5.003*x)*exp(-17*t);
        y=bdy*bell(t,.0025,type==2?.108:.161)+.068*bell(t,.0006,.014)*(noise+s(6.61*x));
        break;}
    case 4:{
        double breath=a.bp(noise,2900,.48);
        double w=1-.033*exp(-36*t)+.0049*s(t*vib+p0)*smooth(t/.17)+.0019*s(t*1.9+p0)+.003*flt.lp(noise,47)-.012*smooth((t-d*.85)/.19);
        phase+=f*w/SR;
        int m0=(art%3==0?0:2),m1=(art==1||art==4?3:1),m2=(art==3||art==6)?2:0;
        double k1=smooth(t/(.083+art*.002)),k2=smooth((u-.53)*2);
        for(int j=1;j<=maxH;j++){
           double coeff=(A[m0][j]*(1-k1)+A[m1][j]*k1)*(1-k2*.74)+A[m2][j]*k2*.74;
           y+=s(phase*j-.025*j-.017*j*j)*coeff;
        }
        y=(y*(.9+.085*s(t*4.7+.32))+.049*breath)*env(t,d,.045,.093)+.038*breath*bell(t,.009,.048);
        break;}
    case 5:{
        phase+=f*(1-.027*exp(-26*t)+.006*s(t*vib)*smooth(t/.156))/SR;
        y=s(phase+.067*s(phase))+.18*s(phase*2.001)+.089*s(phase*3)+.055*s(phase*4.001);
        y=(y+.064*a.bp(noise,f*4,.35))*env(t,d,.036,.094)*(.93+.07*s(t*vib));break;}
    case 6:case 7:case 9:case 10:{
        bool pad=(type==6),bow=(type==7),sharp=type>=9;
        double at=pad?.31:bow?.136:type==9?.016:.007;
        double gate=env(t,d,at,pad?.61:bow?.21:.088);
        double detune=bow?.0017:sharp?.0042:.0034;
        double bends=type==10?-.021*exp(-35*t):0;
        phase+=f*(1+bends+.0024*s(t*(vib+.13)+p0))/SR;
        phaseB+=f*(1+bends+detune+.0018*s(t*3.2+.43))/SR;
        phaseC+=f*(1+bends-detune+.0015*s(t*4.82+.91))/SR;
        double v1=0,v2=0,v3=0,bright=type==10?.95:type==9?.82:bow?.78:.55;
        for(int j=1;j<=min(pad?7:12,maxH);j++){
           double amp=pow(bright,j-1)/pow(j,.95);
           v1+=amp*s(phase*j);v2+=amp*s(phaseB*j);v3+=amp*s(phaseC*j);
        }
        double weight=sharp?.91+.22*exp(-20*t):.88+.11*s(t*1.26+p0);
        y=(.65*v1+.42*(v2+v3)+.05*a.bp(noise,1900,.6))*gate*weight;
        side=(v2-v3)*.38*gate*weight;
        if(type==10)y+=.14*s(2*phase+.09*s(x))*bell(t,.01,.14);
        break;}
    case 8:{
        phase+=f*(1+.036*exp(-42*t))/SR;
        double k=.5+.48*exp(-11*t);
        double top=.3*s(2*phase)+.19*s(3*phase)+.102*s(5*phase)+.064*s(6*phase)*k;
        y=env(t,d,.007,.057)*(.86*s(phase)+k*top+.22*tanh(2.8*(.58*s(phase)+top)));
        break;}
    case 11:{
        double th=51*t+1.81*(1-exp(-45*t))+1.03*(1-exp(-172*t));
        double body=.89*s(th)+.112*s(2*th-.053);
        y=tanh(1.64*body)*bell(t,.0009,.108)+.31*noise*bell(t,.00022,.00415)+.14*s(1470*t)*bell(t,.0002,.003);
        break;}
    case 12:{
        double h=f*t+.21*(1-exp(-49*t));
        double body=.80*s(h)+.34*s(1.494*h);
        double sh=noise-a.lp(noise,2200);
        y=(body*bell(t,.001,.069)+(.66*sh+.31*b.bp(noise,3138,.77))*bell(t,.002,.104)+.35*c.bp(noise,1220,.48)*bell(t,.007,.113));
        break;}
    case 13:{
        double h=f*t+.46*(1-exp(-22*t));
        y=(s(h)+.49*s(h*1.508)*exp(-8*t)+.27*s(h*2.137)*exp(-12*t))*bell(t,.0022,.18)+.18*a.bp(noise,1650,.83)*bell(t,.0005,.016);
        break;}
    case 14:{
        double hi=noise-a.lp(noise,5100);
        y=(1.21*hi+.52*b.bp(noise,9032,.46)+.38*c.bp(noise,7570,.42))*bell(t,.001,d*.35);
        break;}
    case 15:{
        double crisp=.76*a.bp(noise,1235,.37)+.49*b.bp(noise,2900,.3)+.79*(noise-c.lp(noise,1800));
        double strokes=bell(t,.0002,.012)+bell(max(0.,t-.011),.0006,.014)+bell(max(0.,t-.021),.0004,.066);
        y=.7*crisp*strokes;break;}
    case 16:{
        y=5*(a.lp(noise,550)-b.lp(noise,57))+.19*c.bp(noise,2300,.97);
        side=4.4*(z1.lp(n.get(),450)-z2.lp(n.get(),77));
        double e=pow(max(0.,s(.5*u)),1.38)*(.44+.21*s(u*2.65)+.22*s(u*.5));y*=e;side*=e;break;}
    case 17:{
        double tone=130+6570*pow(u,3.2),e=pow(sat(u),2.7)*smooth((d-t)/.038)*1.33;
        y=e*(.49*a.bp(noise,tone,.35)+.68*(noise-b.lp(noise,2300))+.11*s(97*t+83*t*t/d));
        side=e*.57*c.bp(n.get(),tone*.81,.44);
        break;}
    case 18:{
        double e=bell(t,.005,.78);
        y=(noise-a.lp(noise,3300)+.49*b.bp(noise,7133,.35))*e;
        side=(n.get()+.42*c.bp(noise,4880,.43))*e*.61;
        break;}
    case 19:{
        y=(s(t*1298+.145*s(t*2961))+.28*s(t*4212)+.52*noise)*bell(t,.0004,.011);break;}
    case 20:{
        double pch=1+.27*s(u*.85+.12*art)+.021*s(3.9*t)+.046*s(7*u);
        phase+=f*pch/SR;
        double g=sat(s(.499*u));
        y=(s(phase+.068*s(phase))+s(phase*2.01)*.48+.35*s(phase*4+s(u*3)*.28))*g*g;
        break;}
    case 21:{
        y=(s(x)+.32*s(x*2.01)+.13*s(x*4.26))*pow(sat(u),3.9)*smooth((d-t)/.043);break;}
   }
   double guard=smooth((cnt-i)/288.);
   double l=(y+side)*L*guard,r=(y-side)*R*guard;
   auto&v=M[startSample+i];
   v.rl+=l*wet;v.rr+=r*wet;v.el+=l*echo;v.er+=r*echo;
   if(drum){v.dl+=l;v.dr+=r;}
   else{v.l+=l;v.r+=r;}
   if(type==11)v.key=max(double(v.key),exp(-15*t)*volume/.66);
 }
}
struct Delay{
 vector<float>data;int i=0;
 Delay(int samples):data(samples,0.){}
 double read(double mod=0){
    int n=data.size();double x=i+mod;
    if(x<0)x+=n;if(x>=n)x-=n;
    int j=(int)x;return data[j]*(1-x+j)+data[j==n-1?0:j+1]*(x-j);
 }
 void write(double v){data[i++]=v;if(i>=data.size())i=0;}
};
struct Space{
 vector<Delay> lines;
 Filt lows[8],highs[8];
 Space(){for(int n:{1451,1789,2027,2411,2663,2999,3257,3659})lines.emplace_back(n);}
 pair<double,double> tick(double l,double r,int t){
   double S=0,x[8];
   for(int j=0;j<8;j++){
       x[j]=lines[j].read(10+8*s(t*(.21+.073*j)/SR+j*.17));
       x[j]=highs[j].lp(x[j],5260)-lows[j].lp(x[j],128);
       S+=x[j];
   }
   for(int j=0;j<8;j++)lines[j].write((S*.25-x[j])*.905+(j&1?l:r)*(j&2?.31:-.31));
   return {(.42*x[0]+.33*x[3]-.4*x[7]-.36*x[4]),(.42*x[6]+.33*x[1]-.4*x[2]-.36*x[5])};
 }
};
int main(){
  for(int i=0;i<=K+1;i++)tab[i]=sin(tau*i/K);
  string k;double b,p,d,v,pan,room,echo;int art,count=0;
  while(cin>>k>>b>>p>>d>>v>>pan>>room>>echo>>art)instrument(k,b,p,d,v,pan,room,echo,art,++count);
  Delay el(18007),er(24011),pl(1080),pr(1357);Space space;
  Filt e1,e2,e3,e4,dc1,dc2,lp1,lp2;
  double power=0,key=0;
  Filt b1,b2,t1,t2,eLev1,eLev2,h1,h2;
  for(int i=0;i<N;i++){
      Sample &v=M[i];
      double x=el.read(),z=er.read();
      el.write(v.el+.33*e1.lp(z,5250)-.28*e2.lp(z,196));er.write(v.er+.35*e3.lp(x,5600)-.31*e4.lp(x,197));
      auto [a,b]=space.tick(pl.read(),pr.read(),i);
      pl.write(v.rl+x*.61);pr.write(v.rr+z*.61);
      key+=min(1.,(v.key>key?.021:.0029))*(v.key-key);double gain=1-.38*key;
      double l=v.dl+gain*(v.l+a*.70+x*.67);
      double r=v.dr+gain*(v.r+b*.70+z*.67);
      l-=dc1.lp(l,22);r-=dc2.lp(r,22);
      // gentle high shelf, linked stereo soft-knee compressor
      l+=.08*(l-lp1.lp(l,3600));r+=.08*(r-lp2.lp(r,3600));
      l-=.132*b1.lp(l,252);r-=.132*b2.lp(r,252);
      l+=.18*(t1.lp(l,4700)-eLev1.lp(l,775));r+=.18*(t2.lp(r,4700)-eLev2.lp(r,775));
      l-=.34*(l-h1.lp(l,6360));r-=.34*(r-h2.lp(r,6360));
      double rms=(l*l+r*r)*.5; power+=(rms-power)*(power<rms?.0016:.00026);
      double amount=(1./sqrt(1+1.12*power))*1.175;
      double fade=smooth((N-1-i)/(SR*2.4));
      float out[2]={float(fade*tanh(l*amount)),float(fade*tanh(r*amount))};
      fwrite(out,4,2,stdout);
  }
}

