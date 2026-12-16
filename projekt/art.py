import cairocffi as C,numpy as np,math,random
W,H=1080,1920
INK=(.07,.06,.08)
def hx(s): return tuple(int(s[i:i+2],16)/255 for i in(0,2,4))
def mix(a,b,u): return tuple(p+(q-p)*u for p,q in zip(a,b))
BO=[0]
def ss(a,b,t): x=min(max((t-a)/(b-a),0),1);return x*x*(3-2*x)
def back(a,b,t): x=min(max((t-a)/(b-a),0),1);return 1+2.7*(x-1)**3+1.7*(x-1)**2
def jit(p,amp,sd):
    r=random.Random(sd*977+BO[0]*13+len(p));return [(x+r.uniform(-amp,amp),y+r.uniform(-amp,amp)) for x,y in p]
def curve(c,p,closed=True,ten=1):
    k=len(p);c.new_path();c.move_to(*p[0])
    for i in range(k if closed else k-1):
        g=(lambda j:p[j%k]) if closed else (lambda j:p[min(max(j,0),k-1)])
        a,b,d,e=g(i-1),g(i),g(i+1),g(i+2);q=ten/6
        c.curve_to(b[0]+(d[0]-a[0])*q,b[1]+(d[1]-a[1])*q,d[0]-(e[0]-b[0])*q,d[1]-(e[1]-b[1])*q,*d)
    if closed:c.close_path()
def poly(c,p):
    c.new_path();[c.line_to(*q) for q in p];c.close_path()
def shape(c,p,col,lw=7,sm=True,sd=1,shade=None,amp=1.3,dark=.28):
    q=jit(p,amp,sd);(curve if sm else lambda c,p:poly(c,p))(c,q);c.set_source_rgb(*col);c.fill()
    if shade:
        c.save();(curve if sm else lambda c,p:poly(c,p))(c,q);c.clip();dx,dy=shade
        c.set_fill_rule(C.FILL_RULE_EVEN_ODD);c.new_path();c.rectangle(-4000,-4000,8000,8000)
        cp=[(x+dx,y+dy) for x,y in q]
        k=len(cp)
        if sm:
            c.move_to(*cp[0])
            for i in range(k):
                a,b,d,e=cp[i-1],cp[i],cp[(i+1)%k],cp[(i+2)%k]
                c.curve_to(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,*d)
        else: [c.line_to(*z) if i else c.move_to(*z) for i,z in enumerate(cp)]
        c.close_path();c.set_source_rgba(.08,.03,.18,dark);c.fill();c.restore()
    if lw:
        c.set_line_join(C.LINE_JOIN_ROUND);c.set_source_rgb(*INK)
        (curve if sm else lambda c,p:poly(c,p))(c,q);c.set_line_width(lw);c.stroke()
        q2=jit(p,amp*.9,sd+50);(curve if sm else lambda c,p:poly(c,p))(c,q2);c.set_line_width(lw*.45);c.stroke()
def line(c,p,lw=7,col=INK,sd=2,amp=1.2):
    c.set_line_cap(C.LINE_CAP_ROUND);c.set_line_join(C.LINE_JOIN_ROUND);c.set_source_rgb(*col);curve(c,jit(p,amp,sd),False);c.set_line_width(lw);c.stroke()
def circ(x,y,a,b=None,n=12): b=b or a;return [(x+a*math.cos(i*2*math.pi/n),y+b*math.sin(i*2*math.pi/n)) for i in range(n)]
def ell(c,x,y,a,b,col,al=1):
    c.save();c.translate(x,y);c.scale(a,b);c.new_path();c.arc(0,0,1,0,7);c.restore();c.set_source_rgba(*col,al);c.fill()
def glow(c,x,y,r,col,al):
    g=C.RadialGradient(x,y,0,x,y,r);g.add_color_stop_rgba(0,*col,al);g.add_color_stop_rgba(.4,*col,al*.4);g.add_color_stop_rgba(1,*col,0);c.set_source(g);c.rectangle(x-r,y-r,2*r,2*r);c.fill()
def grad(c,x,y,w,h,*st):
    g=C.LinearGradient(0,y,0,y+h)
    for o,col in st:g.add_color_stop_rgb(o,*col)
    c.set_source(g);c.rectangle(x,y,w,h);c.fill()
def txt(c,s,x,y,size,col,font='Poppins',out=0,oc=INK):
    c.select_font_face(font,C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD if font!='Anton' else C.FONT_WEIGHT_NORMAL);c.set_font_size(size);e=c.text_extents(s)
    c.move_to(x-e[2]/2-e[0],y)
    if out:c.text_path(s);c.set_line_join(C.LINE_JOIN_ROUND);c.set_source_rgb(*oc);c.set_line_width(out);c.stroke();c.move_to(x-e[2]/2-e[0],y)
    c.set_source_rgb(*col);c.show_text(s)
SK=hx('f2a27c');SKN=hx('e8785e')
CH=dict(heinz=dict(skin=SK,nose=SKN,hair=hx('5a2f22'),coat=hx('b5482f'),nz=1.1),
 marg=dict(skin=hx('f7b795'),nose=hx('ef8f78'),hair=hx('e2a13a'),coat=hx('2f7f86'),nz=.72),
 oma=dict(skin=hx('eda283'),nose=hx('dd6f5c'),hair=hx('cfcbd6'),coat=hx('6a3f78'),nz=1.2),
 wache=dict(skin=hx('e59a7c'),nose=hx('cf5f50'),hair=hx('33323a'),coat=hx('5f7560'),nz=1.25))
def legs(c,x,y0,y1,s,col):
    for d in(-1,1): shape(c,[(x+d*20*s-60*s*(d<0),y0),(x+d*20*s+60*s*(d>0),y0),(x+d*20*s+54*s*(d>0),y1),(x+d*20*s-54*s*(d<0),y1)],col,8,sm=False,sd=48+d);shape(c,[(x+d*50*s-44*s,y1-26*s),(x+d*50*s+40*s,y1-26*s),(x+d*50*s+62*s,y1+10*s),(x+d*50*s-46*s,y1+10*s)],hx('1c1a20'),7,sm=False,sd=52+d)
def hand(c,x,y,a=0,s=1,col=SK,sd=30,fist=False):
    c.save();c.translate(x,y);c.rotate(a);c.scale(s,s)
    if fist:
        shape(c,[(-38,-28),(0,-42),(40,-30),(46,6),(30,36),(-14,38),(-42,16)],col,6,sd=sd,shade=(-7,-9))
        for i in(-14,6,26): line(c,[(i,-34),(i+4,-8)],4,sd=sd+i)
    else:
        for k,(an,l) in enumerate(((-.75,64),(-.28,84),(.05,88),(.38,76))): 
            e=(30*math.cos(an)+l*math.cos(an*.8),30*math.sin(an)+l*math.sin(an*.8));line(c,[(10,0),e],33,INK,sd+k);
        for k,(an,l) in enumerate(((-.75,64),(-.28,84),(.05,88),(.38,76))):
            e=(30*math.cos(an)+l*math.cos(an*.8),30*math.sin(an)+l*math.sin(an*.8));line(c,[(10,0),e],21,col,sd+k)
        shape(c,[(-40,-30),(5,-42),(42,-28),(46,18),(16,42),(-34,32)],col,6,sd=sd,shade=(-6,-9));line(c,[(0,38),(34,66)],33,INK,sd+7);line(c,[(0,34),(34,66)],21,col,sd+7);ell(c,6,10,26,24,col)
    c.restore()
def head(c,x,y,s,who,look=(.5,0),lid=.22,brow=0,mouth='line',rot=0,flip=1,sweat=0,hat=True,t=0,tint=None):
    """three-quarter head facing right; brow>0 worried, <0 angry"""
    K=CH[who];sk,ns=K['skin'],K['nose'];hr=K['hair']
    if tint: sk,ns,hr=[mix(q,tint[0],tint[1]) for q in(sk,ns,hr)]
    c.save();c.translate(x,y);c.scale(s*flip,s);c.rotate(rot)
    L=7.5
    if who=='marg': shape(c,[(-60,-150),(20,-172),(95,-130),(112,-60),(70,-40),(-40,-30),(-60,60),(-40,118),(-95,128),(-138,70),(-140,-40),(-115,-115)],hr,L,sd=1,shade=(12,-14))
    if who=='oma': shape(c,[(-70,-140),(10,-160),(85,-125),(105,-50),(95,60),(60,128),(0,150),(-70,135),(-125,60),(-128,-60)],hx('a8324a') if not tint else mix(hx('a8324a'),*tint),L,sd=1,shade=(12,-14))
    if who in('heinz','wache'): shape(c,[(-70,-112),(-20,-128),(0,-60),(-40,10),(-62,52),(-100,40),(-112,-30),(-102,-85)],hr,L,sd=2)
    fp=[(-72,-84),(0,-112),(68,-92),(88,-35),(86,30),(66,92),(16,122),(-40,104),(-78,50),(-86,-20)]
    if who=='wache': fp=[(-72,-84),(0,-108),(72,-92),(92,-35),(100,40),(92,104),(24,134),(-44,114),(-86,56),(-88,-20)]
    shape(c,fp,sk,L,sd=3,shade=(13,-9))
    if who!='oma' and who!='marg': shape(c,[(-74,-18),(-56,-26),(-44,-4),(-52,26),(-72,24),(-84,4)],sk,6,sd=4,shade=(5,-5))
    if who=='marg':
        shape(c,[(-84,-40),(-66,-120),(10,-146),(80,-122),(96,-70),(58,-86),(8,-74),(-40,-60),(-62,-10),(-66,40),(-90,40)],hr,L,sd=5,shade=(6,-12));ell(c,-66,62,10,10,hx('fff2d0'));line(c,[(-30,-116),(20,-126),(62,-108)],4,mix(hr,INK,.45),6)
        shape(c,[(-92,-78),(-40,-118),(20,-132),(84,-110),(90,-92),(20,-112),(-36,-98),(-86,-58)],hx('d8433a'),5,sd=77)
    if who=='heinz': shape(c,[(-92,-30),(-104,-92),(-52,-140),(30,-152),(92,-120),(86,-74),(48,-92),(-8,-78),(-44,-66),(-56,-28)],hr,L,sd=5,shade=(6,-12));line(c,[(-40,-112),(14,-128),(62,-116)],4,mix(hr,(1,.8,.6),.25),6)
    if who=='oma':
        shape(c,[(-66,-60),(-50,-102),(10,-118),(70,-98),(82,-66),(40,-84),(-10,-78)],hr,6,sd=5)
    ell(c,8,42,24,17,SKN,.45);ell(c,76,40,13,15,SKN,.35)
    # eyes
    for ex,ey,a,b,k in((4,-24,27,25,0),(66,-27,20,23,1)):
        c.save();curve(c,circ(ex,ey,a,b));c.set_source_rgb(1,.98,.93);c.fill_preserve();c.clip()
        ell(c,ex+look[0]*a*.5,ey+look[1]*b*.5,9.5,10.5,INK);ell(c,ex+look[0]*a*.5-3,ey+look[1]*b*.5-4,3,3,(1,1,1))
        c.rectangle(ex-a-5,ey-b-5,2*a+10,2*b*lid+5);c.set_source_rgb(*mix(sk,INK,.14));c.fill()
        if lid>.15: c.rectangle(ex-a-5,ey+b*(1-.35*lid),2*a+10,b);c.set_source_rgb(*mix(sk,INK,.08));c.fill()
        c.restore();line(c,circ(ex,ey,a,b)+[(ex+a,ey)],4.5,sd=8+k,amp=.6)
        if lid>0: line(c,[(ex-a,ey-b+2*b*lid),(ex+a,ey-b+2*b*lid)],6,sd=9+k,amp=.5)
        d=1 if k==0 else -1;bc=mix(hr,INK,.5) if who!='oma' else hx('8c8794');line(c,[(ex-a*1.05,ey-b-13-(d*-10*brow)),(ex,ey-b-21),(ex+a*1.05,ey-b-13-(d*10*brow))],12 if who!='marg' else 7,bc,10+k)
        if who=='marg': line(c,[(ex-a*(1-2*k*1),ey-b*.4),(ex-a*(1-2*k*1)*1.35,ey-b*.75)],5,sd=19+k)
    if who=='oma':
        for ex,ey,r in((4,-22,37),(70,-25,29)): line(c,circ(ex,ey,r)+[(ex+r,ey)],7,hx('2b2230'),12)
        line(c,[(-33,-26),(-74,-34)],6,hx('2b2230'),13)
    n=K['nz'];shape(c,[(30,-30*n),(50,-22*n),(62+22*n,10*n),(62+26*n,32*n),(58+8*n,46*n),(34,42*n),(22,28*n)],ns,6.5,sd=14,shade=(-5,-8),dark=.2)
    c.save();c.translate(0,0);ell(c,56+14*n,14*n,7*n,5*n,(1,.85,.75),.6);c.restore()
    my=76
    if who=='wache': shape(c,[(6,58),(44,50),(86,56),(92,72),(50,68),(8,76)],hr,5,sd=15);my=90
    lip=hx('b3202f') if who=='marg' else INK
    if mouth=='line': line(c,[(18,my),(44,my+4),(68,my-2)],7,lip,16)
    elif mouth=='smile': shape(c,[(10,my-8),(42,my+2),(76,my-12),(66,my+18),(38,my+26),(18,my+14)],hx('5d1420'),6,sd=16);c.save();curve(c,[(16,my-5),(42,my+4),(70,my-8),(64,my+4),(40,my+12),(20,my+5)]);c.set_source_rgb(1,.97,.9);c.fill();c.restore()
    elif mouth=='o': shape(c,circ(44,my+6,15,19),hx('5d1420'),6,sd=16)
    elif mouth=='grit': shape(c,[(10,my-8),(74,my-12),(76,my+12),(14,my+16)],(1,.97,.9),6,sm=False,sd=16);[line(c,[(q,my-8),(q+1,my+13)],4,sd=17) for q in(26,42,58)]
    elif mouth=='wobble': line(c,[(14,my+6),(26,my-2),(38,my+6),(50,my-2),(64,my+5)],7,lip,16)
    if who=='wache' and hat:
        g=hx('4d6350');shape(c,[(-118,-118),(-60,-172),(30,-196),(112,-168),(122,-122),(60,-104),(-40,-96)],g,L,sd=20,shade=(12,-16));shape(c,[(-96,-112),(-20,-118),(96,-120),(100,-84),(0,-74),(-92,-76)],hx('3a4a3e'),L,sd=21)
        shape(c,[(-10,-84),(60,-92),(128,-84),(140,-62),(70,-62),(0,-62)],hx('15151b'),L,sd=22);ell(c,52,-136,15,15,hx('d9a52e'));ell(c,52,-136,8,8,hx('a8262c'))
    if sweat:
        for k,(a,b) in enumerate(((-58,-60),(-34,20),(84,-70))):
            u=(t*.8+k*.37)%1;yy=b+u*46;c.new_path();c.move_to(a,yy-15);c.curve_to(a+12,yy+3,a+7,yy+12,a,yy+12);c.curve_to(a-7,yy+12,a-12,yy+3,a,yy-15);c.set_source_rgba(.75,.93,1,.95*(1-u**3));c.fill_preserve();c.set_source_rgb(*INK);c.set_line_width(3);c.stroke()
    c.restore()
def bust(c,x,y,s,who,flip=1,**k):
    K=CH[who];co=K['coat'];c.save();c.translate(x,y);c.scale(s*flip,s)
    shape(c,[(-38,80),(40,90),(48,170),(-50,170)],mix(K['skin'],INK,.15),7,sd=40)
    shape(c,[(-60,140),(-150,172),(-205,250),(-230,520),(230,520),(196,250),(140,176),(62,146),(6,190)],co,8,sd=41,shade=(22,-12))
    if who=='wache':
        shape(c,[(-60,140),(4,190),(-30,235),(-95,170)],mix(co,INK,.3),6,sd=42);shape(c,[(62,146),(4,190),(40,235),(100,172)],mix(co,INK,.3),6,sd=43);[ell(c,8,y0,11,11,hx('d9a52e')) for y0 in(270,350,430)];line(c,[(-150,180),(40,500)],20,hx('3b2a20'),44)
    else:
        shape(c,[(-60,138),(6,196),(-40,262),(-104,168)],mix(co,(1,.9,.8),.18),6,sd=42);shape(c,[(62,144),(6,196),(50,258),(104,172)],mix(co,(1,.9,.8),.18),6,sd=43);line(c,[(6,200),(4,510)],6,sd=44)
        if who=='heinz': shape(c,[(-6,186),(18,186),(24,210),(16,300),(-2,300),(-12,212)],hx('26333f'),5,sd=45)
    c.restore();head(c,x,y,s,who,flip=flip,**k)
def car(c,x,y,s,t=0,v=0,screen=True,flat=0,cut=0,driver=None,duck=0,night=0,marg=False,oma=False,bricks=0,eyes=0,up=False,flip=1,dk={}):
    c.save();c.translate(x,y);c.scale(s*flip,s);bob=math.sin(t*23)*2.2*(v>0);R=hx('d32f2a')
    ell(c,0,4,480,20,(.02,.02,.05),.45)
    sq=14*flat
    c.save();c.translate(0,bob+sq)
    # interior back wall
    if driver:
        c.save()
        if not up: c.translate(0,0)
        hy=-300+duck*112;hxx=-62+duck*34
        if duck<.6: shape(c,[(-130,-180),(-118,-235+duck*40),(-70,-250+duck*50),(-10,-232+duck*30),(16,-180)],CH['heinz']['coat'],6,sd=60)
        head(c,hxx,hy,.66,'heinz',rot=duck*.5,**driver)
        c.restore()
    line(c,[(52,-252),(86,-196)],11,INK,61);line(c,[(34,-262),(62,-240)],11,INK,62)
    if driver: line(c,[(-64,-196),(0,-188),(44,-244)],38,INK,63);line(c,[(-64,-196),(0,-188),(40,-240)],25,CH['heinz']['coat'],63);ell(c,48,-248,18,18,INK);ell(c,48,-248,13,13,SK)
    if screen: 
        c.new_path();c.move_to(112,-212);c.line_to(58,-338);c.line_to(74,-340);c.line_to(134,-212);c.close_path();c.set_source_rgba(.75,.92,.97,.45);c.fill();line(c,[(118,-208),(62,-338)],10,hx('c9ced6'),64);line(c,[(124,-206),(68,-340)],4,INK,65)
    B=[(-452,-92),(-456,-150),(-425,-196),(-330,-214),(-215,-218),(-152,-212),(-128,-186),(40,-182),(78,-214),(200,-212),(340,-196),(430,-164),(462,-120),(456,-74),(330,-54),(0,-48),(-330,-54)]
    shape(c,B,R,8,sd=66,shade=(0,-26),dark=.35)
    line(c,[(-420,-178),(-230,-200),(-160,-196)],5,mix(R,(1,1,1),.55),67,.6);line(c,[(110,-198),(300,-186),(400,-160)],5,mix(R,(1,1,1),.55),68,.6)
    line(c,[(-128,-180),(-136,-120),(-116,-70)],4.5,sd=69);line(c,[(58,-180),(66,-110),(52,-66)],4.5,sd=70);line(c,[(20,-142),(44,-142)],8,hx('d8dce2'),71)
    shape(c,circ(418,-146,24,27),hx('fff0b8'),6,sd=72);shape(c,[(440,-104),(478,-104),(480,-80),(440,-80)],hx('cfd5dd'),5,sd=73);shape(c,[(-440,-104),(-478,-104),(-480,-80),(-440,-80)],hx('cfd5dd'),5,sd=74);ell(c,-448,-142,9,15,hx('ffb03a'))
    if cut>0:
        c.save();p=[(-432,-84),(-434,-148),(-408,-186),(-324,-202),(-196,-204),(-188,-76),(-300,-70)]
        ox,oy=-305,-135;p=[(ox+(a-ox)*cut,oy+(b-oy)*cut) for a,b in p];curve(c,p);c.set_source_rgb(.10,.07,.13);c.fill_preserve();c.clip()
        glow(c,-310,-120,170,hx('ffa548'),.35)
        if oma:
            shape(c,[(-424,-70),(-420,-128),(-370,-150),(-300,-128),(-270,-70)],CH['oma']['coat'],5,sd=75,shade=(0,-12));line(c,[(-400,-84),(-372,-122),(-330,-86)],5,sd=76)
            shape(c,[(-424,-92),(-396,-100),(-374,-84),(-390,-68),(-424,-68)],hx('3a2a3a'),4,sd=76)
            kw=dict(look=(.3,0),lid=.1,brow=.9,mouth='wobble',t=t);kw.update(eyes or {});head(c,-300,-136,.45,'oma',rot=.12+.03*math.sin(t*9)*(v>0),**kw)
        for i in range(int(bricks)):
            r,q=divmod(i,9);bx=-428+q*27+(r%2)*9;by=-82-0*r
            if r==0: poly(c,[(bx,-88),(bx+25,-88),(bx+25,-74),(bx,-74)])
            elif r==1: poly(c,[(-432+(q%3)*9-(0),-100-13*(q//1)),(-412+(q%3)*3,-100-13*q),(-412+(q%3)*3,-88-13*q),(-432,-88-13*q)])
            else: poly(c,[(-212,-88-13*q),(-190,-88-13*q),(-190,-76-13*q),(-212,-76-13*q)])
            c.set_source_rgb(*hx('b8573a'));c.fill_preserve();c.set_source_rgb(*INK);c.set_line_width(3);c.stroke()
        c.restore();line(c,p+[p[0]],7,hx('f5c33b'),78)
    if marg:
        c.save();p=[(-176,-78),(-180,-204),(-124,-184),(0,-178),(34,-170),(36,-78)];curve(c,p);c.set_source_rgb(.10,.07,.13);c.fill_preserve();c.clip();glow(c,-80,-110,140,hx('ffa548'),.35)
        shape(c,[(-176,-74),(-172,-112),(-120,-124),(-50,-106),(-30,-74)],CH['marg']['coat'],5,sd=79,shade=(0,-12));head(c,-30,-122,.37,'marg',look=(.2,-.8),lid=.1,brow=.8,mouth='line',rot=.25);c.restore();line(c,p+[p[0]],7,hx('f5c33b'),80)
    c.restore()
    for wx in(-300,290):
        gh=cut>.3 and wx<0
        if gh: c.push_group()
        c.save();c.translate(wx,-66+sq*.9);shape(c,circ(0,-6,88,84),hx('1c1016'),0,sd=81)
        c.scale(1+.07*flat,1-.13*flat);shape(c,circ(0,2,72,70),hx('23232b'),7,sd=82);shape(c,circ(0,0,40),hx('c9ced6'),5,sd=83);c.rotate(t*v)
        for k in range(8): line(c,[(0,0),(36*math.cos(k*.785),36*math.sin(k*.785))],4,hx('6d727c'),84,.3)
        ell(c,0,0,11,11,hx('eef0f4'));c.restore()
        if gh: c.pop_group_to_source();c.rectangle(-480,-62,1000,90);c.save();c.clip();c.paint();c.restore()
    c.restore()
def barrier(c,x0,x1,y,h=46,bars=0,t=0,sd=90):
    """bars: 0..1 progress of dropped grille"""
    if bars>0:
        n=11
        for k in range(n):
            u=back(k/n*.8,k/n*.8+.2,bars)
            if bars<k/n*.8: continue
            xx=x0+(k+.5)*(x1-x0)/n;line(c,[(xx,y),(xx,y+320*u)],22,INK,sd+k);line(c,[(xx,y),(xx,y+320*u)],12,hx('aab2bd'),sd+k)
    shape(c,[(x0,y-h/2),(x1,y-h/2),(x1,y+h/2),(x0,y+h/2)],hx('f2ede2'),0,sm=False,sd=sd,amp=0)
    c.save();c.rectangle(x0,y-h/2,x1-x0,h);c.clip();w=h*1.9
    for k in range(int((x1-x0)/w/2)+2): poly(c,[(x0+2*k*w,y-h/2),(x0+(2*k+1)*w,y-h/2),(x0+(2*k+1)*w-h*.6,y+h/2),(x0+2*k*w-h*.6,y+h/2)]);c.set_source_rgb(*hx('cf2b2b'));c.fill()
    c.rectangle(x0,y+h*.2,x1-x0,h*.4);c.set_source_rgba(.08,.03,.18,.3);c.fill();c.restore();shape_l(c,x0,x1,y,h,sd)
def shape_l(c,x0,x1,y,h,sd):
    p=[(x0,y-h/2),(x1,y-h/2),(x1,y+h/2),(x0,y+h/2)];poly(c,jit(p,1.3,sd));c.set_source_rgb(*INK);c.set_line_width(8);c.stroke()
def dim(c,x,y0,y1,label,u,col=hx('ffd23c'),lx=150,size=92):
    if u<=0:return
    m=(y0+y1)/2;a,b=m+(y0-m)*u,m+(y1-m)*u
    for w,cc in((20,INK),(10,col)):
        line(c,[(x,a),(x,b)],w,cc,95,.4)
        for yy,d in((a,1),(b,-1)): line(c,[(x-34,yy),(x+34,yy)],w,cc,96,.4);line(c,[(x-18,yy+d*26),(x,yy+d*4)],w,cc,97,.3);line(c,[(x+18,yy+d*26),(x,yy+d*4)],w,cc,98,.3)
    if label: c.save();c.translate(x+lx,m+size*.35);c.scale(u,u);txt(c,label,0,0,size,col,'Anton',18);c.restore()
def skyline(c,y,sd,col,hmin=120,hmax=420,win=None,x0=-500,x1=1600):
    r=random.Random(sd);x=x0
    while x<x1:
        w=r.randint(110,230);h=r.randint(hmin,hmax);poly(c,[(x,y),(x,y-h),(x+w*.12,y-h-r.choice((0,36,50))),(x+w*.88,y-h-r.choice((0,36,50))),(x+w,y-h),(x+w,y)]);c.set_source_rgb(*col);c.fill()
        if win:
            for wy in range(int(y-h+30),int(y-40),62):
                for wx in range(int(x+20),int(x+w-30),44):
                    if r.random()<.22: c.rectangle(wx,wy,18,28);c.set_source_rgb(*win);c.fill()
        x+=w+r.randint(-6,26)
def wall(c,x0,x1,y,h,col,wire=True,sd=100):
    shape(c,[(x0,y-h),(x1,y-h),(x1,y),(x0,y)],col,8,sm=False,sd=sd)
    c.rectangle(x0,y-h*.35,x1-x0,h*.35);c.set_source_rgba(.05,.03,.15,.2);c.fill()
    r=random.Random(sd);k=x0;bw=150
    while k<x1: line(c,[(k,y-h+4),(k,y-4)],5,mix(col,INK,.6),sd+int(k)%97);k+=bw
    line(c,[(x0,y-h*.5),(x1,y-h*.5)],4,mix(col,INK,.45),sd+3)
    shape(c,[(x0,y-h-16),(x1,y-h-16),(x1,y-h+14),(x0,y-h+14)],mix(col,(1,1,1),.12),7,sm=False,sd=sd+4)
    if wire:
        for dy in(52,86):
            line(c,[(x0+i*60,y-h-dy+(8 if i%2 else 0)) for i in range(int((x1-x0)/60)+2)],4,sd=sd+dy)
            for i in range(int((x1-x0)/90)+1): xx=x0+i*90+20;line(c,[(xx-9,y-h-dy-9),(xx+9,y-h-dy+12)],4,sd=sd+i);line(c,[(xx+9,y-h-dy-9),(xx-9,y-h-dy+12)],4,sd=sd+i)
        for i in range(int((x1-x0)/270)+1): xx=x0+i*270+30;line(c,[(xx,y-h-10),(xx-14,y-h-100)],9,sd=sd+i)
def tower(c,x,y,s,col,light=None,ang=0):
    c.save();c.translate(x,y);c.scale(s,s)
    if light:
        c.save();c.translate(0,-500);c.rotate(ang);g=C.LinearGradient(0,0,1100,0);g.add_color_stop_rgba(0,*light,.6);g.add_color_stop_rgba(1,*light,0);c.new_path();c.move_to(0,0);c.line_to(1200,-170);c.line_to(1200,170);c.close_path();c.set_source(g);c.fill();c.restore()
    shape(c,[(-42,0),(-34,-420),(34,-420),(42,0)],col,7,sm=False,sd=110);shape(c,[(-95,-420),(-105,-545),(105,-545),(95,-420)],mix(col,(1,1,1),.08),7,sm=False,sd=111);shape(c,[(-80,-450),(-86,-525),(86,-525),(80,-450)],light or hx('22303a'),5,sm=False,sd=112);line(c,[(0,-450),(0,-525)],5,sd=113);shape(c,[(-125,-545),(-90,-600),(90,-600),(125,-545)],mix(col,INK,.35),7,sm=False,sd=114);c.restore()
def scooter(c,x,y,s):
    c.save();c.translate(x,y);c.scale(s,s);g=hx('7fb3a6');ell(c,0,3,190,14,(.02,.02,.05),.35)
    for wx in(-120,130): shape(c,circ(wx,-42,42),hx('23232b'),7,sd=120);shape(c,circ(wx,-42,19),hx('c9ced6'),5,sd=121)
    shape(c,[(-185,-70),(-170,-150),(-90,-165),(-40,-120),(-20,-60),(60,-55),(92,-215),(120,-215),(118,-60),(80,-30),(-60,-32),(-110,-80)],g,7,sd=122,shade=(0,-16));shape(c,[(-180,-166),(-120,-190),(-40,-176),(-50,-154),(-170,-150)],hx('4a2b22'),6,sd=123);line(c,[(104,-215),(96,-270),(60,-278)],11,sd=124);shape(c,circ(122,-225,20,22),hx('fff0b8'),6,sd=125);c.restore()
