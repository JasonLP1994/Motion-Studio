from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np
INB='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf';F=lambda s:ImageFont.truetype(INB,s);W,H=2560,1440
def base(f,x0,y0,w):
    im=Image.open(f).convert('RGB').crop((x0,y0,x0+w,y0+int(w*9/16))).resize((W,H),Image.LANCZOS)
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.08).filter(ImageFilter.UnsharpMask(4,90,2))
    x=np.linspace(0,1,W)[None,:,None];k=np.clip((x-0.36)/0.13,0,1)**0.8;y=np.linspace(0,1,H)[:,None,None];bg=np.array([70,8,14])*(1-0.75*np.sqrt(((x-0.7)/0.45)**2+((y-0.5)/0.8)**2)).clip(0.1,1);return Image.fromarray((np.asarray(im)*(1-k)+bg*k).clip(0,255).astype(np.uint8))
def fit(d,t,mw,s):
    while d.textlength(t,font=F(s))>mw: s-=6
    return F(s)
def txt(d,x,y,t,f,c):d.text((x,y),t,font=f,fill=c,stroke_width=14,stroke_fill=(0,0,0),anchor='lm')
a=base('a_20.0.png',1130,300,2700);d=ImageDraw.Draw(a);X=1010
f=fit(d,'VERY TIRED',1180,260);txt(d,X,470,'VERY TIRED',f,(235,235,235));w=d.textlength('VERY TIRED',font=f);d.line([(X-20,530),(X+w+20,410)],fill=(255,40,55),width=46)
f=fit(d,'EXHAUSTED',1480,340);txt(d,X,860,'EXHAUSTED',f,(255,205,50))
b=base('a_19.6.png',1040,300,2700);d=ImageDraw.Draw(b);f=fit(d,'VERY',1350,560);txt(d,1090,720,'VERY',f,(255,255,255));w=d.textlength('VERY',font=f)
for y0,y1 in ((960,480),(480,960)): d.line([(1070,y0),(1110+w,y1)],fill=(255,40,55),width=66)
O='/home/user/motion_graphics/'
for n,i in (('A',a),('B',b)): i.resize((1280,720),Image.LANCZOS).save(O+f'Very_Thumbnail_{n}.jpg',quality=95)
S=Image.new('RGB',(1920,700));S.paste(a.resize((960,540)),(0,0));S.paste(b.resize((960,540)),(960,0));S.paste(a.resize((240,135)),(0,555));S.paste(b.resize((240,135)),(260,555));S.save('S.jpg')
