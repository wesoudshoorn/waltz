#!/usr/bin/python3
"""NP 28 rolled profile to Waltz Work Display's real barred I.

00-38  Original axonometric projection and section dimensions.
42-62  Keep the hatch field fixed as the matched paths become cv09.
62-88  Project successive extents of the complete shaped line onto the paper.
88-119 Let the finished working drawing read.
"""
import os,sys
import importlib.util
from pathlib import Path
press=Path(os.getenv('PRESS_ROOT',Path(__file__).resolve().parents[2]/'press'))
sys.path.insert(0,str(press))
from tools2 import *
spec=importlib.util.spec_from_file_location('beam',press/'section/section.py')
beam=importlib.util.module_from_spec(spec)
spec.loader.exec_module(beam)
word='I-BEAM'
Q=[L(word[:j],820,100,tr=10,f='cv09=1') for j in range(1,len(word)+1)]
I=Q[0];W=Q[-1];final=861000/W[1]
for k,q in enumerate(Q):
    assert list(q[0])[:-1]==list(W[0])[:len(list(q[0]))-1]
def hermite(f,keys):
    for (a,x,v),(b,y,w) in zip(keys,keys[1:]):
        if f<b:
            u=clamp((f-a)/(b-a))
            return x+(y-x)*sm(u)+(b-a)*u*(1-u)*((1-u)*v-u*w)
    return keys[-1][1]
def project(f):
    m=at(f,46,62,lambda p: .45*gain(p)+.55*sm(p))
    h=hermite(f,[(45,753.2,0),(62,799,0),(68,684,-28),(72,555,-40),(76,412,-29),(80,313,-22),(84,237,-15),(88,final,0)])
    if f<=62:
        wid=h*mix(119/280,.630,m)
        return h,540-wid/2,540+wid/2,m
    x=hermite(f,[(62,540-799*.315,0),(68,250,-11),(72,194,-13),(76,150,-8),(80,125,-3.8),(84,114,-1.8),(88,109.5,0)])
    # Let each dimension tick move out only once. At every 4-frame
    # detent it touches the far edge of that complete shaped prefix.
    # Keep the zoom smooth while putting a little emphasis on each stop.
    marks=[(62,799,540-799*.315),(72,555,194),(76,412,150),
           (80,313,125),(84,237,114),(88,final,109.5)]
    for j,((a,h0,x0),(b,h1,x1)) in enumerate(zip(marks,marks[1:])):
        if f<=b:
            phase=at(f,a,b)
            h=mix(h,hi(h0,h1,phase),.28)
            x=mix(x,hi(x0,x1,phase),.28)
            u=hi(x0+h0*Q[j][1]/1000,x1+h1*Q[j+1][1]/1000,phase)
            return h,x,u,m
    return h,x,970.5,m
def guides(f,h,x,u):
    lo=540-h/2;hiY=540+h/2
    dim=1-at(f,42,47)
    b=at(f,45,63)
    t=at(f,62,87)
    for y in (lo,hiY):
        line((mix(x-155,42,t),y),(mix(u+185,1040,t),y),2-.3*b,ink,.64-.01*b)
    for xx in (x,u):
        line((xx,mix(lo-120.4,lo-115,b)),(xx,hiY+61+48*b),1.7,ink,.42+.21*b)
    if dim:
        for l,j in [(lo,1),(hiY,-1)]:
            line((u+117,l),(u+117,l+j*300),2,ink,dim)
            line((u+105,l+12),(u+129,l-12),4,ink,dim)
        tag('280',u+117,540,dim,h=44)
        tag('119',540,lo-75,dim,h=40)
        line((540,lo-46),(540,hiY+48),2,hot,dim,(22,10,4,10))
        text('NP 28',x-96,540,45,ink,650,100,dim,.5,35,-pi/2)
    # A pair of continuous diagonal dimension ticks lock to the changing
    # extent of the drawing and open up for the original profile name.
    mid=(u+x)/2;v=lo-75
    gap=(u-x-180)*.5*(1-at(f,46,52))+86*at(f,85,92)
    for xx,j in [(x,1),(u,-1)]:
        line((xx-16*j,v),(mid-j*gap,v),2)
        line((xx-11,v+11),(xx+11,v-11),4)
    text('NP 28',540,v,39,ink,590,100,at(f,88,94))
def render_hatch(shape,sw):
    c=r.ctx;c.new_path();c.append_path(shape);color(light);c.fill_preserve()
    c.save();c.clip()
    for l in range(-660,1900,16):line((0,l),(1080,l-910),2.1,ink)
    c.restore()
    c.new_path();c.append_path(shape);color(ink);c.set_line_width(sw);c.stroke()
def section(f):
    c=r.ctx
    back(light)
    if f<=38:
        beam.drawProfile(f)
        return
    h,x,u,m=project(f)
    guides(f,h,x,u)
    c.save();c.new_path()
    if f<=62:
        for j,(a,b) in enumerate(zip(beam.source,beam.dest)):
            pts=(a*(1-m)+b*m).reshape(-1,2)*h/280+540
            if j==0:c.move_to(*pts[0])
            elif len(pts)==3:c.curve_to(*pts.ravel())
            else:c.line_to(*pts[0])
        c.close_path()
    else:
        clip(0,0,u+2.1,1080)
        draw(W,x,540,h,ink,align=0,mode='path')
    render_hatch(c.copy_path(),4-.2*at(f,62,87))
    c.restore()
def render(f,sz=2160):
    return make(section,f,sz)
def bitmap(im,n=1080):
    return Image.frombuffer('RGB',(im.get_width(),im.get_height()),im.get_data(),'raw','BGRX',0,1).resize((n,n),Image.Resampling.LANCZOS)
def proof():
    frames=[0,10,17,24,31,38,45,49,53,56,60,65,69,72,74,76,78,80,82,84,86,88,92,110]
    sheet=Image.new('RGB',(4*288,6*288))
    for j,f in enumerate(frames):
        z=bitmap(render(f,1080),288)
        sheet.paste(z,((j%4)*288,(j//4)*288))
    sheet.save('section.jpg',quality=95)
    for tag,f in zip('abc',[0,38,110]):
        bitmap(render(f)).save(f'section-{tag}.webp',lossless=True,method=6)
def video():
    args='ffmpeg -v error -y -f rawvideo -s 1080x1080 -r 30 -pix_fmt rgb24 -i - -filter_threads 1 -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -preset medium -crf 12 -pix_fmt yuv420p -g 30 -movflags +faststart section.mp4'
    out=subprocess.Popen(args.split(),stdin=subprocess.PIPE)
    for f in range(120):
        n=11 if 9<=f<=26 or 64<=f<=88 else (6 if 3<=f<=36 or 42<=f<=93 else 1)
        shutter=.30 if 62<f<89 else .38
        if f<95:
            for j in range(n):
                im=render(f+((j+.5)/n-.5)*shutter)
                if not j:
                    canvas=im;avg=ca.Context(canvas)
                else:
                    avg.set_source_surface(im);avg.paint_with_alpha(1/(j+1))
            canvas.flush()
            data=bitmap(canvas).tobytes()
        out.stdin.write(data)
    out.stdin.close()
    if out.wait():raise RuntimeError('H.264 encoding failed')
if __name__=='__main__':
    proof()
    if 'proof' not in sys.argv:video()
