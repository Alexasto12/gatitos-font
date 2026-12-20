from PIL import Image, ImageDraw, ImageFont
import sys
style=sys.argv[1]; chars=sys.argv[2]; out=sys.argv[3]; size=int(sys.argv[4]) if len(sys.argv)>4 else 230
f=ImageFont.truetype(f'fonts/Gatitos-{style}.ttf',size); lab=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
cols=5; cw=int(size*1.45); ch=int(size*1.35)
rows=(len(chars)+cols-1)//cols
im=Image.new('RGB',(cols*cw,rows*ch),(250,246,240)); d=ImageDraw.Draw(im)
for i,c in enumerate(chars):
    x=(i%cols)*cw; y=(i//cols)*ch
    d.rectangle([x,y,x+cw-1,y+ch-1],outline=(225,215,205))
    d.text((x+8,y+4),c,font=lab,fill=(160,140,130))
    d.text((x+cw//2,y+int(size*1.05)),c,font=f,fill=(42,20,24),anchor='ms')
im.save(out)
