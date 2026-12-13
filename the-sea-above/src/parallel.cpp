// Optional low-memory Linux renderer.  Identical frame(i) and BGRA stream.
// The large read-only star/sea atlas stays shared by COW. A worker may draw
// while another writes, but only one may hold the output token at a time.
#include <unistd.h>
#include <sys/wait.h>
#include <signal.h>
#define main serial_entry
#include "film.cpp"
#undef main
struct Pair{int start[2],done[2];pid_t pid=-1;};
static bool recv1(int fd){char a;return read(fd,&a,1)==1;}
static bool send1(int fd){return write(fd,"+",1)==1;}
static int emit(int frame){
    photo(frame);scene.flush();
    return fwrite(scene.px.data(),4,W*H,stdout)!=W*H || fflush(stdout)!=0;
}
int main(int argc,char **argv){
    if(argc<3||string(argv[1])=="stills")return serial_entry(argc,argv);
    int a=atoi(argv[1]),b=atoi(argv[2]);
    if(a<0 || b<=a || b>7200)return 1;
    readScore();for(int i=0;i<65536;i++)sintab[i]=sin(i*TAU/65536.);
    caches();c=scene.canvas;
    int count=4;
    if(getenv("SEA_WORKERS"))count=clamp(atoi(getenv("SEA_WORKERS")),1,6);
    ifstream mem("/proc/meminfo");string s;
    while(getline(mem,s)){
        long long kb=0;
        if(sscanf(s.c_str(),"MemAvailable: %lld",&kb)==1){
            if(kb<450000)count=1;else if(kb<620000)count=min(count,2);break;
        }
    }
    count=min(count,b-a);
    cerr<<"render "<<a<<".."<<b-1<<" | "<<count<<" paint lanes"<<endl;
    if(count==1){for(int f=a;f<b;f++)if(emit(f))return 2;return 0;}
    vector<Pair> P(count);
    for(auto &p:P)if(pipe(p.start)||pipe(p.done))return 3;
    bool good=true;
    for(int j=0;j<count;j++){
        Pair &p=P[j];p.pid=fork();
        if(p.pid==0){
            for(int k=0;k<count;k++){
                close(P[k].start[1]);close(P[k].done[0]);
                if(k!=j){close(P[k].start[0]);close(P[k].done[1]);}
            }
            for(int f=a+j;f<b;f+=count){
                photo(f);scene.flush();
                if(!recv1(p.start[0])||fwrite(scene.px.data(),4,W*H,stdout)!=W*H||fflush(stdout)!=0||!send1(p.done[1]))_exit(4);
            }
            _exit(0);
        }
        if(p.pid<0){good=false;break;}
    }
    signal(SIGPIPE,SIG_IGN);
    for(auto &p:P){close(p.start[0]);close(p.done[1]);}
    for(int f=a;good && f<b;f++){
        auto &p=P[(f-a)%count];good=send1(p.start[1])&&recv1(p.done[0]);
    }
    for(auto &p:P){close(p.start[1]);close(p.done[0]);}
    for(auto &p:P)if(p.pid>0){
        int status=0;
        if(waitpid(p.pid,&status,0)<0||!WIFEXITED(status)||WEXITSTATUS(status))good=false;
    }
    return good?0:5;
}
