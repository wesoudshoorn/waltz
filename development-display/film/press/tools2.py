from motor import *
ink='10110f'; light='f6f5ef'; hot='ff602a'
def line(p,q,w=2,c=ink,a=1,dash=()):
 k=r.ctx;k.save();k.new_path();k.move_to(*p);k.line_to(*q);k.set_dash(dash);k.set_line_width(w);color(c,a);k.stroke();k.restore()
def poly(points,fill=None,c=ink,w=2,a=1):
 k=r.ctx;k.new_path()
 for i,(x,y) in enumerate(points):
  if i==0:k.move_to(x,y)
  else:k.line_to(x,y)
 k.close_path()
 if fill:color(fill,a);k.fill_preserve()
 color(c,a);k.set_line_width(w);k.stroke()
def text(s,x,y,h,c=ink,w=540,d=100,a=1,al=.5,tr=30,ang=0,**kw):
 z=L(s,w,d,tr=tr,**kw)
 draw(z,x,y,h,c,0,a,al,ang)
def gain(x):
 x=clamp(x);return x**3/(x**3+(1-x)**3)
def punch(x):return 1-(1-clamp(x))**4.2
def zoom(a,b,t):return a*(b/a)**clamp(t)
def tag(s,x,y,a=1,al=.5,c=ink,h=33):
 text(s,x,y,h,c,600,100,a,al)
def square(x,y,w,c=hot):rect(x-w/2,y-w/2,w,w,c)
def dot(x,y,w,c=hot):circ(x,y,w*.5,c)
def group(a):
 r.ctx.push_group()
def endgroup(a):
 r.ctx.pop_group_to_source();r.ctx.paint_with_alpha(clamp(a))
