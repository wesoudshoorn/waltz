import sys
from PIL import Image, ImageDraw, ImageFont
for sample,width,height,cap,x in [('WA',4800,4000,1650,760),('WALTZ WORK',9600,4000,1000,0)]:
 font=ImageFont.truetype(sys.argv[1],round(1.4*cap))
 font.set_variation_by_axes([795,100,50,0,0,0])
 text=sample
 m=Image.new('L',(width,height))
 d=ImageDraw.Draw(m)
 b=d.textbbox((0,0),text,font=font)
 if x==0:x=round((width-b[2])/2)
 d.text((x,round((height-b[3]+b[1])/2)-b[1]),text,fill=255,font=font)
 print(text, 'bbox',m.getbbox(), b)
 label=sample.replace(' ','')
 open(label+'.mask','wb').write(m.tobytes())
 m.thumbnail((650,650))
 m.save(label+'.png')
