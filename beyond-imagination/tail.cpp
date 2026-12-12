
void Frame::post(float exposure){
 constexpr int B=4,U=W/B,H1=H/B;vector<V> small(U*H1),aux(U*H1);
 for(int j=0;j<H1;j++)for(int i=0;i<U;i++){
 V d{};for(int y=0;y<B;y++)for(int k=B*(j*W+i)+y*W,l=k+B;k<l;k++){
 V b=img[k];float m=max(b.x,max(b.y,b.z));if(m>.58f)d+=b*min(.74f,(m-.58f)*.88f);
 }
 small[j*U+i]=d*(1.f/(B*B));}
 auto blur=[&](int rad){float s=1.f/(2*rad+1);
 for(int y=0;y<H1;y++){V u=small[y*U]*rad;for(int k=0;k<=rad;k++)u+=small[y*U+k];
 for(int x=0;x<U;x++){aux[y*U+x]=u*s;u+=small[y*U+min(U-1,x+rad+1)]-small[y*U+max(0,x-rad)];}}
 for(int x=0;x<U;x++){V u=aux[x]*rad;for(int j=0;j<=rad;j++)u+=aux[j*U+x];
 for(int y=0;y<H1;y++){small[y*U+x]=u*s;u+=aux[min(H1-1,y+rad+1)*U+x]-aux[max(0,y-rad)*U+x];}}};
 blur(2);blur(2);vector<V> mid=small;blur(7);blur(8);blur(7);
 for(int k=0;k<U*H1;k++)small[k]=small[k]*.42f+mid[k]*.28f;
 auto tone=[](float x){return x<.692f?x:1-.308f/(1+3.26f*(x-.692f));};
 for(int j=0;j<H;j++){
 float v=j*.25f;int y=min(int(v),H1-2);float sy=v-y;float h=1-.135f*sq((j-H*.5f)/(H*.5f));
 for(int i=0,k=j*W;i<W;i++,k++){
 float s=i*.25f;int x=min(int(s),U-2);float sx=s-x;auto *z=small.data()+y*U+x;
 V g=mix(mix(z[0],z[1],sx),mix(z[U],z[U+1],sx),sy);
 V w=(img[k]+g)*((h-.138f*sq((i-W*.5f)/(W*.5f)))*exposure);
 float noise=(r(k+idx*3899)-.5f)*2.76f+.45f;
 rgb[3*k]=(unsigned char)clamp(255*tone(w.x)+noise,0.f,255.f);
 rgb[3*k+1]=(unsigned char)clamp(255*tone(w.y)+noise,0.f,255.f);
 rgb[3*k+2]=(unsigned char)clamp(255*tone(w.z)+noise,0.f,255.f);
 }}}
int main(int argc,char **argv){
 for(int i=0;i<(int)size(words);i++)caption[i].load(words[i]);
 if(argc>=3&&string(argv[1])=="--still"){
 Frame a;for(int i=2;i<argc;i++){
 int id=atoi(argv[i]);a.render(id,id<0);
 std::cout.write((char*)&a.rgb[0],N*3);}return 0;}
 int start=argc>1?atoi(argv[1]):0,end=argc>2?atoi(argv[2]):3600,workers=argc>3?atoi(argv[3]):3;
 auto t0=chrono::steady_clock::now();vector<Frame> a(workers);
 #pragma omp parallel num_threads(workers)
 {
 int j=omp_get_thread_num();
 #pragma omp for schedule(dynamic,1) ordered
 for(int f=start;f<end;f++){
 a[j].render(f);
 #pragma omp ordered
 {
 if(fwrite(a[j].rgb.data(),1,3*N,stdout)!=3*N)exit(3);
 if((f+1)%60==0||f==end-1)cerr<<"Rendered "<<f+1<<" frames  "<<chrono::duration<double>(chrono::steady_clock::now()-t0).count()<<" s"<<endl;
 }
 }}
}

