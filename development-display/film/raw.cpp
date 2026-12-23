#include <cmath>
#include <cstdint>
#include <algorithm>
extern "C" {
using V=void*;
V hb_draw_funcs_create();
void hb_draw_funcs_set_move_to_func(V,V,V,V);
void hb_draw_funcs_set_line_to_func(V,V,V,V);
void hb_draw_funcs_set_quadratic_to_func(V,V,V,V);
void hb_draw_funcs_set_cubic_to_func(V,V,V,V);
void hb_draw_funcs_set_close_path_func(V,V,V,V);
void hb_font_draw_glyph(V,unsigned,V,V);
struct pen{float *p; float x,y;void set(float a,float b){x=a;y=b;*p++=a;*p++=b;}};
void move(V,pen*c,V,float x,float y,V){*c->p++=0;c->set(x,y);}
void line(V,pen*c,V,float x,float y,V){*c->p++=1;c->set(x,y);}
void curve(V,pen*c,V,float a,float b,float e,float f,float x,float y,V){*c->p++=2;c->set(a,b);c->set(e,f);c->set(x,y);}
void quad(V,pen*c,V,float a,float b,float x,float y,V){curve(0,c,0,(c->x+a*2)/3,(c->y+b*2)/3,(x+a*2)/3,(y+b*2)/3,x,y,0);}
void closep(V,pen*c,V,V){*c->p++=3;}
int outline(V font,unsigned gid,float *p){
 static V df=nullptr;
 if(!df){df=hb_draw_funcs_create();hb_draw_funcs_set_move_to_func(df,(V)move,0,0);hb_draw_funcs_set_line_to_func(df,(V)line,0,0);hb_draw_funcs_set_cubic_to_func(df,(V)curve,0,0);hb_draw_funcs_set_quadratic_to_func(df,(V)quad,0,0);hb_draw_funcs_set_close_path_func(df,(V)closep,0,0);}
 pen c={p,0,0};hb_font_draw_glyph(font,gid,df,&c);return c.p-p;
}
void grain(uint8_t* data,int w,int h,unsigned k,int power){
 for(int i=0;i<h*w;i++,data+=4){
  k^=k<<13;k^=k>>17;k^=k<<5;
  int n=(int(k&255)+int((k>>8)&255)+int((k>>16)&255)-382)*power/384;
  for(int c=0;c<3;c++)data[c]=std::clamp(int(data[c])+n,0,255);
 }
}
}
