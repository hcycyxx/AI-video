// A restrained halation pass for glass, lantern and specular cues.
void grade(unsigned char* rgba,int w,int h) {
 constexpr int ds=8;
 const int ww=(w+ds-1)/ds,hh=(h+ds-1)/ds;
 vector<float> a(ww*hh),b(ww*hh);
 for(int y=0;y<h;y+=2){
  auto p=rgba+y*w*4;auto scan=a.data()+ww*(y/ds);
  for(int x=0;x<w;x+=2,p+=8) {
   float l=.31f*p[0]+.56f*p[1]+.13f*p[2];
   float bright=std::max(0.f,l-192.f);
   scan[x/ds]+=bright*bright*(1.f/(16*63*63));
  }
 }
 for(int round=0;round<3;round++){
  int r=round==0?1:2;
  for(int y=0;y<hh;y++)for(int x=0;x<ww;x++) {
    float z=0;for(int dx=-r;dx<=r;dx++)z+=a[y*ww+std::clamp(x+dx,0,ww-1)];
    b[y*ww+x]=z/(2*r+1);
  }
  for(int y=0;y<hh;y++)for(int x=0;x<ww;x++){
   float z=0;for(int dy=-r;dy<=r;dy++)z+=b[std::clamp(y+dy,0,hh-1)*ww+x];
   a[y*ww+x]=z/(2*r+1);
  }
 }
 vector<float> row(ww+1),gain(w),xgrid(w);
 for(int x=0;x<w;x++)xgrid[x]=std::pow(2.f*x/w-1,2);
 for(int y=0;y<h;y++){
  float v=std::clamp((y-3.f)/ds,0.f,float(hh-1));int j=int(v);
  const float* src0=a.data()+j*ww,*src1=a.data()+std::min(hh-1,j+1)*ww;
  for(int i=0;i<ww;i++)row[i]=src0[i]+(src1[i]-src0[i])*(v-j);
  row[ww]=row[ww-1];
  for(int x=0;x<w;x++){float u=std::max((x-3.f)/ds,0.f);int i=int(u);gain[x]=row[i]+(row[i+1]-row[i])*(u-i);}
  float vignet=1.018f-.013f*std::pow(2.f*y/h-1,2);
  auto p=rgba+y*w*4;
  for(int x=0;x<w;x++) {
   float r=p[x*4],g=p[x*4+1],b=p[x*4+2];
   float l=.24f*r+.66f*g+.10f*b;
   float vig=vignet-.014f*xgrid[x];
   float halo=std::min(1.0f,gain[x]*(1.14f-l/258.f));
   float c=1.004f+0.062f*l/255.f;
   float light=(l-104.f)*(.048f-l*.000094f)-.011f*l;
   float rr=vig*(r+light+(r-l)*.051f)+halo*36.f+2.f;
   float gg=vig*(g+light+(g-l)*.051f)+halo*29.f+1.2f;
   float bb=vig*(b+light+(b-l)*.051f)+halo*22.f+4.4f-.026f*l;
   p[x*4]=std::clamp(int(rr+.5f),0,255);p[x*4+1]=std::clamp(int(gg+.5f),0,255);p[x*4+2]=std::clamp(int(bb+.5f),0,255);
  }
 }
}
