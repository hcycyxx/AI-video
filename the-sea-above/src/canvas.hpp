// Lightweight public C ABI declarations; libcairo2 runtime, no vendor code.
#pragma once
#include <iostream>
#include <fstream>
#include <cstdint>
#include <cmath>
#include <ctime>
#include <algorithm>
#include <vector>
#include <string>
using namespace std;
typedef void CV;
extern "C" {
 CV* cairo_create(CV*);CV* cairo_image_surface_create_for_data(unsigned char*,int,int,int,int);
 void cairo_destroy(CV*); void cairo_surface_destroy(CV*);void cairo_surface_mark_dirty(CV*);void cairo_surface_flush(CV*);
 void cairo_new_path(CV*);void cairo_move_to(CV*,double,double);void cairo_line_to(CV*,double,double);
 void cairo_curve_to(CV*,double,double,double,double,double,double);void cairo_close_path(CV*);
 void cairo_arc(CV*,double,double,double,double,double);void cairo_arc_negative(CV*,double,double,double,double,double);
 void cairo_rectangle(CV*,double,double,double,double);void cairo_paint(CV*);void cairo_paint_with_alpha(CV*,double);void cairo_set_operator(CV*,int);
 void cairo_stroke(CV*);void cairo_stroke_preserve(CV*);void cairo_fill(CV*);void cairo_fill_preserve(CV*);void cairo_clip(CV*);
 void cairo_set_line_width(CV*,double);void cairo_set_line_cap(CV*,int);void cairo_set_line_join(CV*,int);void cairo_set_antialias(CV*,int);
 void cairo_set_source_rgba(CV*,double,double,double,double);void cairo_set_source(CV*,CV*);
 void cairo_set_source_surface(CV*,CV*,double,double);CV* cairo_get_source(CV*);
 void cairo_save(CV*);void cairo_restore(CV*);void cairo_translate(CV*,double,double);void cairo_rotate(CV*,double);void cairo_scale(CV*,double,double);
 CV* cairo_pattern_create_linear(double,double,double,double);CV* cairo_pattern_create_radial(double,double,double,double,double,double);
 void cairo_pattern_add_color_stop_rgba(CV*,double,double,double,double,double);void cairo_pattern_set_filter(CV*,int);void cairo_pattern_destroy(CV*);
 void cairo_select_font_face(CV*,const char*,int,int);void cairo_set_font_size(CV*,double);void cairo_show_text(CV*,const char*);
 void cairo_text_path(CV*,const char*);void cairo_text_extents(CV*,const char*,double*);
 int cairo_surface_write_to_png(CV*,const char*);
}
constexpr int W=1920,H=1080;
constexpr double TAU=M_PI*2,PI=M_PI;
using U=uint32_t;
inline double sat(double a){return min(1.,max(0.,a));}
inline double sm(double a){a=sat(a);return a*a*(3-2*a);}
inline double sm(double a,double b,double t){return sm((t-a)/(b-a));}
inline double mix(double a,double b,double k){return a+(b-a)*k;}
inline double fract(double x){return x-floor(x);}
inline double ease(double t){return .5-.5*cos(sat(t)*PI);}
inline double sqr(double a){return a*a;}
inline U hash1(U n){n ^= n>>16;n *= 0x7feb352du;n ^= n>>15;n *= 0x846ca68bu;n ^= n>>16;return n;}
inline double rnd(int i,int seed=0){return hash1(U(i)*0x9e3779b9u+U(seed)*2634513u)*(1./4294967296.);}
inline double noise(double x,double y){
 int a=floor(x),b=floor(y);double k=sm(x-a),v=sm(y-b);
 return mix(mix(rnd(a,b),rnd(a+1,b),k),mix(rnd(a,b+1),rnd(a+1,b+1),k),v);
}
inline double fbm(double x,double y,int N=6){
 double z=0,w=.51;
 for(int i=0;i<N;i++){z+=noise(x,y)*w;w*=.49;double a=1.76*x-.97*y+86.1;y=.97*x+1.76*y+34.2;x=a;}return z;
}
inline int R(U x){return (x>>16)&255;} inline int G(U x){return (x>>8)&255;} inline int B(U x){return x&255;}
inline int byteok(int x){return min(255,max(0,x));}
inline U rgb(int r,int g,int b){return (byteok(r)<<16)|(byteok(g)<<8)|byteok(b);}
inline U tint(U a,U b,double k){k=sat(k);return rgb(mix(R(a),R(b),k)+.5,mix(G(a),G(b),k)+.5,mix(B(a),B(b),k)+.5);}
inline U light(U a,U b,double k=1.){return rgb(R(a)+R(b)*k,G(a)+G(b)*k,B(a)+B(b)*k);}
struct Surf {
 int w,h;vector<U> px;CV *im,*canvas;
 Surf(int w=W,int h=H):w(w),h(h),px(w*h,0){
   im=cairo_image_surface_create_for_data((unsigned char*)px.data(),0,w,h,w*4);canvas=cairo_create(im);
   cairo_set_line_join(canvas,1);cairo_set_line_cap(canvas,1);
 }
 ~Surf(){cairo_destroy(canvas);cairo_surface_destroy(im);}
 inline void flush(){cairo_surface_flush(im);}inline void dirty(){cairo_surface_mark_dirty(im);}
 int png(const string& f){return cairo_surface_write_to_png(im,f.c_str());}
};
struct V{double x=0,y=0;V operator+(V b)const{return {x+b.x,y+b.y};} V operator-(V b)const{return{x-b.x,y-b.y};} V operator*(double t)const{return{x*t,y*t};}};
CV*c=nullptr;
struct Scope{CV*old=nullptr;
 Scope(){cairo_save(c);} Scope(Surf& s){old=c;c=s.canvas;cairo_save(c);} ~Scope(){cairo_restore(c);if(old)c=old;}
};
inline void tr(double x,double y){cairo_translate(c,x,y);}inline void rot(double r){cairo_rotate(c,r);}inline void scale(double x,double y){cairo_scale(c,x,y);}inline void scl(double x){scale(x,x);}
inline void place(double x,double y,double z=1,double r=0){tr(x,y);rot(r);scl(z);}
inline void M(double x,double y){cairo_move_to(c,x,y);}inline void L(double x,double y){cairo_line_to(c,x,y);} inline void C(double x,double y,double x2,double y2,double x3,double y3){cairo_curve_to(c,x,y,x2,y2,x3,y3);}
inline void M(V a){M(a.x,a.y);}inline void L(V a){L(a.x,a.y);}inline void C(V a,V b,V d){C(a.x,a.y,b.x,b.y,d.x,d.y);}
inline void X(){cairo_close_path(c);}inline void rect(double x,double y,double w,double h){cairo_rectangle(c,x,y,w,h);}
inline void circle(double x,double y,double r){if(r>0)cairo_arc(c,x,y,r,0,TAU);}
inline void arc(double x,double y,double r,double a,double b){cairo_arc(c,x,y,r,a,b);}
inline void ellipse(double x,double y,double r,double h){if(r<.000001||h<.000001)return;Scope sc;tr(x,y);scale(r,h);circle(0,0,1);}
inline void clip(){cairo_clip(c);} inline void clear(){cairo_new_path(c);}
inline void color(U col,double a=1){cairo_set_source_rgba(c,R(col)/255.,G(col)/255.,B(col)/255.,sat(a));}
struct Stop{double t;U col;double a=1;};
inline void apply(CV*pat,initializer_list<Stop> stops){for(auto z:stops)cairo_pattern_add_color_stop_rgba(pat,z.t,R(z.col)/255.,G(z.col)/255.,B(z.col)/255.,sat(z.a));cairo_set_source(c,pat);cairo_pattern_destroy(pat);}
inline void grad(double x,double y,double x1,double y1,initializer_list<Stop> stops){apply(cairo_pattern_create_linear(x,y,x1,y1),stops);}
inline void rad(double x,double y,double r,initializer_list<Stop> stops){apply(cairo_pattern_create_radial(x,y,0,x,y,r),stops);}
inline void fill(){cairo_fill(c);}inline void fil(U col,double a=1){color(col,a);fill();}
inline void st(double w){cairo_set_line_width(c,w);cairo_stroke(c);}inline void stroke(U col,double w=1,double a=1){color(col,a);st(w);}
inline void wash(U col,double a=1){color(col,a);cairo_paint(c);} 
inline void dot(double x,double y,double r,U col,double a=1){circle(x,y,r);fil(col,a);}
inline void line(double x,double y,double x2,double y2,U col,double w=1,double a=1){M(x,y);L(x2,y2);stroke(col,w,a);}
inline void glow(double x,double y,double r,U col,double a=1){
 if(r<.2||a<.003)return;
 rad(x,y,r,{{0,col,a},{.16,col,.71*a},{.45,col,.25*a},{.74,col,.058*a},{1,col,0}});
 rect(x-r,y-r,2*r,2*r);fill();
}
inline void screenAdd(){cairo_set_operator(c,12);}inline void over(){cairo_set_operator(c,2);}
inline void put(Surf&s,double x=0,double y=0,double z=1,double a=1){
 Scope b;tr(x,y);scl(z);
 cairo_set_source_surface(c,s.im,0,0);cairo_pattern_set_filter(cairo_get_source(c),4);
 if(a>=1)cairo_paint(c);else cairo_paint_with_alpha(c,sat(a));
}
inline void star(double x,double y,double r,U col=0xfff8ca,double a=1,double z=.52){if(r<.1||a<.005)return;
 M(x,y-r);C(x+.05*r,y-.12*r,x+.12*r,y-.06*r,x+r*z,y);C(x+.12*r,y+.06*r,x+.05*r,y+.12*r,x,y+r);C(x-.05*r,y+.12*r,x-.12*r,y+.06*r,x-r*z,y);C(x-.12*r,y-.06*r,x-.05*r,y-.12*r,x,y-r);fil(col,a);}
inline void txt(const char* value,double x,double y,double size,U col, double alpha,bool cn=false,bool heavy=false){
 Scope sc;tr(x,y);cairo_select_font_face(c,cn?"Noto Serif CJK SC":"Liberation Serif",0,heavy);cairo_set_font_size(c,size);
 double bounds[6]={};cairo_text_extents(c,value,bounds);M(-bounds[2]*.5-bounds[0],0);color(col,alpha);cairo_show_text(c,value);
}

