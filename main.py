"""It Was Already Like That.

A cat sitting on a keyboard, paw still planted on a glowing key,
other paw raised in denial, innocent sideways glance, monitor
behind it full of gibberish. Drawn with a tiny standard-library
rasteriser (2x supersampled, box downsampled, PNG via zlib): no
clock, no random, no network, so two runs are byte-identical.
Gate: /output/entry.png, 1024x1024, <=1 MiB.
"""


# Tiny stdlib rasteriser: 2x supersample, box downsample, PNG via zlib.
import math, struct, zlib, os
S=2; W=H=1024
class Canvas:
    def __init__(self,bg):
        self.w,self.h=W*S,H*S
        self.px=bytearray(bg*(self.w*self.h))
    def _set(self,x,y,c):
        if 0<=x<self.w and 0<=y<self.h:
            i=(y*self.w+x)*3; self.px[i:i+3]=bytes(c)
    def span(self,y,x0,x1,c):
        if y<0 or y>=self.h: return
        x0=max(0,x0); x1=min(self.w-1,x1)
        if x1<x0: return
        i=(y*self.w+x0)*3; self.px[i:i+(x1-x0+1)*3]=bytes(c)*(x1-x0+1)
    def ellipse(self,cx,cy,rx,ry,c,rot=0):
        cx,cy,rx,ry=cx*S,cy*S,rx*S,ry*S
        ca,sa=math.cos(rot),math.sin(rot)
        R=int(math.hypot(rx,ry))+2
        for y in range(int(cy-R),int(cy+R)+1):
            dy=y-cy; lo=None; hi=None
            # solve quadratic for x extent
            # ((dx*ca+dy*sa)/rx)^2+((-dx*sa+dy*ca)/ry)^2<=1
            A=(ca/rx)**2+(sa/ry)**2; B=2*dy*sa*ca*(1/rx**2-1/ry**2); C=(dy*sa/rx)**2+(dy*ca/ry)**2-1
            disc=B*B-4*A*C
            if disc<0: continue
            sq=math.sqrt(disc); x0=int(cx+(-B-sq)/(2*A)); x1=int(cx+(-B+sq)/(2*A))
            self.span(y,x0,x1,c)
    def circle(self,cx,cy,r,c): self.ellipse(cx,cy,r,r,c)
    def rrect(self,x,y,w,h,r,c):
        x,y,w,h,r=x*S,y*S,w*S,h*S,r*S
        for yy in range(int(y),int(y+h)+1):
            dy=min(yy-y,y+h-yy)
            inset=0 if dy>=r else r-math.sqrt(max(0,r*r-(r-dy)**2))
            self.span(yy,int(x+inset),int(x+w-inset),c)
    def poly(self,pts,c):
        pts=[(x*S,y*S) for x,y in pts]
        ys=[p[1] for p in pts]
        for y in range(int(min(ys)),int(max(ys))+1):
            xs=[]
            for (x0,y0),(x1,y1) in zip(pts,pts[1:]+pts[:1]):
                if (y0<=y<y1) or (y1<=y<y0):
                    xs.append(x0+(y-y0)*(x1-x0)/(y1-y0))
            xs.sort()
            for i in range(0,len(xs)-1,2):
                self.span(y,int(xs[i]),int(xs[i+1]),c)
    def line(self,x0,y0,x1,y1,w,c):
        n=max(2,int(math.hypot(x1-x0,y1-y0)*S))
        for i in range(n+1):
            t=i/n; self.circle(x0+(x1-x0)*t,y0+(y1-y0)*t,w/2,c)
    def arc(self,cx,cy,r,a0,a1,w,c):
        n=max(8,int(abs(a1-a0)*r*S/2))
        for i in range(n+1):
            a=a0+(a1-a0)*i/n
            self.circle(cx+r*math.cos(a),cy+r*math.sin(a),w/2,c)
    def save(self,path):
        out=bytearray()
        for y in range(H):
            out.append(0)
            r0=(2*y)*self.w*3; r1=(2*y+1)*self.w*3
            for x in range(W):
                i0=r0+6*x; i1=r1+6*x
                for k in range(3):
                    out.append((self.px[i0+k]+self.px[i0+3+k]+self.px[i1+k]+self.px[i1+3+k])//4)
        def chunk(t,data):
            ch=struct.pack(">I",len(data))+t+data
            return ch+struct.pack(">I",zlib.crc32(t+data)&0xffffffff)
        png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0)) \
            +chunk(b"IDAT",zlib.compress(bytes(out),9))+chunk(b"IEND",b"")
        assert len(png)<=1048576, len(png)
        os.makedirs(os.path.dirname(path),exist_ok=True)
        open(path,"wb").write(png)
        return len(png)

def draw(path):
    c=Canvas((32,36,58))
    # room glow
    c.ellipse(512,430,520,420,(44,50,80))
    c.ellipse(720,300,340,260,(58,72,110))
    # monitor, top right, screen full of gibberish
    c.rrect(560,60,420,300,26,(18,20,32))
    c.rrect(584,84,372,252,16,(190,240,225))
    c.rrect(584,84,372,44,16,(120,200,190))
    for i,(x,y,w,col) in enumerate([
        (610,150,300,(60,90,110)),(610,182,340,(230,110,90)),(610,214,240,(60,90,110)),
        (610,246,330,(90,140,220)),(610,278,200,(60,90,110)),(610,310,280,(230,170,60))]):
        # gibberish: broken letter-like ticks; segment widths come from
        # position arithmetic only, so the screen text stays identical
        # on every run (no random source anywhere in the drawing).
        xx=x
        while xx<x+w:
            seg=14+((xx*7+i*13)%22)
            c.rrect(xx,y,min(seg,x+w-xx),13,5,col)
            xx+=seg+12
    c.rrect(748,360,44,60,8,(18,20,32)); c.rrect(680,414,180,18,8,(18,20,32))
    # desk
    c.rrect(0,760,1024,264,0,(92,64,48))
    c.rrect(0,760,1024,26,0,(116,82,60))
    # keyboard slab in perspective
    c.poly([(70,1024),(150,720),(874,720),(954,1024)],(38,42,60))
    c.poly([(96,1000),(168,742),(856,742),(928,1000)],(54,60,84))
    # keys rows
    keycols=[(232,236,248),(210,218,240),(232,236,248),(200,225,245)]
    for row in range(4):
        y=762+row*58; inset=190-row*26; kw=64+row*8
        for col in range(9):
            x=inset+col*(kw+10)
            if 380<x<640 and row<2: continue  # cat sits here
            c.rrect(x,y,kw,42,10,keycols[(row+col)%4])
            c.rrect(x+8,y+8,kw-16,10,5,(255,255,255))
    # spacebar
    c.rrect(330,952,364,46,14,(232,236,248))
    # tail curling around keyboard
    c.arc(812,830,110,math.pi*0.9,math.pi*2.05,46,(240,150,70))
    c.arc(812,830,110,math.pi*1.55,math.pi*1.75,48,(200,105,45))
    # cat body sitting on keys
    cat=(245,160,80); dark=(205,110,50); cream=(255,232,200)
    c.ellipse(470,700,215,185,cat)
    c.ellipse(470,745,140,125,cream)
    # stripes on body
    for x,y,r in [(330,640,-0.5),(610,640,0.5),(310,720,-0.3),(630,720,0.3)]:
        c.ellipse(x,y,52,16,dark,rot=r)
    # hind paws on keyboard
    c.ellipse(320,862,86,42,cat); c.ellipse(640,862,86,42,cat)
    for x in (288,322,356,608,642,676):
        c.line(x,838,x,872,7,dark)
    # raised denying paw (left, palm out)
    c.line(350,640,215,470,58,cat)
    c.circle(205,445,62,cat)
    c.ellipse(205,450,38,34,(255,190,190))
    for dx,dy in [(-38,-34),(-13,-46),(13,-46),(38,-34)]:
        c.ellipse(205+dx,445+dy,15,19,(255,190,190))
    # planted paw pressing a glowing key (right)
    c.line(600,660,730,800,60,cat)
    c.rrect(664,846,136,54,14,(255,196,60))   # depressed glowing key
    c.rrect(678,854,108,15,6,(255,240,180))
    c.ellipse(732,824,72,40,cat)
    for x in (700,732,764):
        c.line(x,806,x,842,7,dark)
    # motion ticks by pressed key
    for x,y in [(640,800),(822,800),(732,762)]:
        c.line(x,y,x+(x-732)//3,y-34,9,(255,214,90))
    # head, huge, close-up
    c.poly([(300,330),(345,140),(470,255)],cat)   # left ear
    c.poly([(640,330),(595,140),(470,255)],cat)   # right ear
    c.poly([(330,300),(358,190),(435,260)],(255,190,190))
    c.poly([(610,300),(582,190),(505,260)],(255,190,190))
    c.ellipse(470,400,235,205,cat)
    c.ellipse(470,480,150,105,cream)
    # forehead stripes
    for x in (400,470,540):
        c.rrect(x-11,222,22,58,10,dark)
    # innocent wide eyes, glancing sideways away from screen
    for cx in (385,555):
        c.ellipse(cx,395,52,62,(255,255,255))
        c.ellipse(cx-20,400,27,36,(40,60,50))
        c.circle(cx-28,384,10,(255,255,255))
    # raised innocent brows
    c.arc(385,340,48,math.pi*1.15,math.pi*1.85,10,dark)
    c.arc(555,340,48,math.pi*1.15,math.pi*1.85,10,dark)
    # nose + flat denying mouth
    c.poly([(448,478),(492,478),(470,502)],(240,130,140))
    c.line(470,502,470,522,8,(150,80,60))
    c.line(425,532,515,532,9,(150,80,60))
    # whiskers
    for dy in (-18,0,18):
        c.line(330,490+dy,215,478+dy*2,6,(255,240,220))
        c.line(610,490+dy,725,478+dy*2,6,(255,240,220))
    # blush
    c.ellipse(320,500,36,20,(255,170,160)); c.ellipse(620,500,36,20,(255,170,160))
    # sweat drop of denial
    c.poly([(712,300),(742,372),(682,372)],(150,220,250))
    c.circle(712,376,30,(150,220,250))
    c.circle(700,362,9,(255,255,255))
    return c.save(path)
if __name__=="__main__":
    draw("/output/entry.png")
