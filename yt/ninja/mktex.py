from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random
random.seed(2); F=lambda n,s: ImageFont.truetype(f'/home/claude/h2r/fonts/{n}.ttf',s); O='/home/claude/h2r/tex/'
def paperbg(w,h,c=(240,234,220)):
    im=Image.new('RGB',(w,h),c); px=Image.effect_noise((w,h),16).convert('L'); return Image.blend(im,Image.merge('RGB',(px,)*3),.07)
im=paperbg(1240,1600); d=ImageDraw.Draw(im); ink=(28,32,44)
d.text((110,110),'BEFORE YOU RIDE IT',font=F('osw',92),fill=ink); d.line((110,240,1130,240),fill=ink,width=5)
for i,t in enumerate(['Headlight','Warranty','Road use','Noise','Inspection']):
    y=300+i*235; d.text((110,y),t,font=F('garb',66),fill=ink); d.line((110,y+200,1130,y+200),fill=(150,145,135),width=2)
    for k in range(2): d.line((110,y+110+k*34,430-k*90,y+110+k*34),fill=(190,184,172),width=8)
im.save(O+'paper.png')
im=paperbg(1240,1600); d=ImageDraw.Draw(im); d.text((110,110),'SUPERCHARGER REQUEST',font=F('osw',84),fill=ink); d.line((110,235,1130,235),fill=ink,width=5)
for i,t in enumerate(['Small enough for a motorcycle','No intercooler','Very high power']):
    d.text((110,300+i*110),'•  '+t,font=F('gar',62),fill=ink)
for i,t in enumerate(['Supplier A','Supplier B','Supplier C']): 
    y=740+i*250; d.text((110,y),t,font=F('garb',66),fill=ink); d.line((110,y+190,1130,y+190),fill=(150,145,135),width=2)
im.save(O+'request.png')
def stamp(t,n,c=(196,22,28)):
    f=F('arch',150); w=int(f.getlength(t))+120; im=Image.new('RGBA',(w,260),c+(0,)); d=ImageDraw.Draw(im); d.rounded_rectangle((10,10,w-10,250),18,outline=c+(255,),width=16); d.text((60,38),t,font=f,fill=c+(255,))
    nz=Image.effect_noise((w,260),90).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v:255 if v>78 else 90); a=im.getchannel('A'); im.putalpha(Image.composite(a,Image.new('L',a.size,0),nz)); im.save(O+n+'.png'); print(n,w/260)
for t,n in [('NO HEADLIGHT','s1'),('NO WARRANTY','s2'),('NOT FOR ROADS','s3'),('120 DECIBELS','s4'),('EVERY 15 HOURS','s5'),('NO','no')]: stamp(t,n)
im=Image.new('RGB',(1500,1050),(176,138,84)); px=Image.effect_noise((1500,1050),30).convert('L'); im=Image.blend(im,Image.merge('RGB',(px,)*3),.10); d=ImageDraw.Draw(im)
d.rectangle((90,110,820,470),outline=(60,40,22),width=8); d.text((140,130),'PROJECT',font=F('type',88),fill=(50,34,20)); d.text((140,230),'8200',font=F('type',230),fill=(50,34,20)); im.save(O+'folder.png')
im=Image.new('RGB',(1400,1000),(38,52,74)); d=ImageDraw.Draw(im)
for x in range(0,1400,50): d.line((x,0,x,1000),fill=(52,70,98),width=2)
for y in range(0,1000,50): d.line((0,y,1400,y),fill=(52,70,98),width=2)
w=(225,232,240)
for cx,r in((330,175),(1060,185)):
    for q,wd in((r,10),(r-34,5),(r-52,4),(46,5),(16,6)): d.ellipse((cx-q,690-q,cx+q,690+q),outline=w,width=wd)
    for k in range(6):
        import math; an=k*1.047; d.line((cx+46*math.cos(an),690+46*math.sin(an),cx+(r-52)*math.cos(an),690+(r-52)*math.sin(an)),fill=w,width=5)
L=lambda *p,wd=7: d.line(p,fill=w,width=wd,joint='curve')
L(330,690,430,470,455,395); L(360,690,458,480); L(300,300,345,255,420,300,455,395,620,330,740,345,800,420,1010,395,1190,300,1230,330,1120,430,960,470,820,500); L(250,420,235,360,300,300); L(250,420,300,470,430,500,500,640,640,790,860,790,830,640,820,500); L(300,300,360,205,430,290)
d.ellipse((620,560,760,700),outline=w,width=6); d.ellipse((660,600,720,660),outline=w,width=5); L(500,520,620,520,620,640,500,640,wd=5)
for k in range(5): L(510,535+k*22,610,535+k*22,wd=3)
L(820,640,1060,690,wd=10); L(820,600,1040,660,wd=6); L(700,770,980,800,1210,740,wd=14); d.ellipse((262,330,330,398),outline=w,width=6); L(455,395,420,372,395,372,wd=8)
d.text((60,60),'1984',font=F('type',120),fill=w); im.save(O+'sketch.png')
# dashboard faces
for v in range(340,402):
    im=Image.new('RGB',(640,400),(4,6,9)); d=ImageDraw.Draw(im); t=str(v); f=F('osw',230); x=(640-f.getlength(t))/2; d.text((x,20),t,font=f,fill=(255,255,255) if v<381 else (255,106,26)); d.text((250,300),'km/h',font=F('osw',56),fill=(150,160,175)); im.save(f'{O}d{v}.png')
