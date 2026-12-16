from art import *
import art,pickle,sys,subprocess,os,cv2
S,CAPS,DUR=pickle.load(open('t.pkl','rb'));ST={k:(a,b,e) for k,a,b,e in S};N=int(DUR*30)
class cam:
    def __init__(s,c,d,px=0,py=0,z=1,ox=540,oy=960): s.c=c;s.a=(d,px,py,z,ox,oy)
    def __enter__(s):
        d,px,py,z,ox,oy=s.a;zz=1+(z-1)*d;c=s.c;c.save();c.translate(ox-px*d,oy-py*d);c.scale(zz,zz);c.translate(-ox,-oy)
    def __exit__(s,*a): s.c.restore()
def haze(c,y,h,col,al):
    g=C.LinearGradient(0,y,0,y+h);g.add_color_stop_rgba(0,*col,0);g.add_color_stop_rgba(.5,*col,al);g.add_color_stop_rgba(1,*col,0);c.set_source(g);c.rectangle(-800,y,2700,h);c.fill()
def night(c): grad(c,-600,-400,2300,2700,(0,hx('0b1830')),(.45,hx('1d4358')),(.62,hx('3f7a80')),(1,hx('16303d')))
def stars(c):
    r=random.Random(4)
    for _ in range(60): ell(c,r.uniform(-200,1300),r.uniform(-100,800),2.4,2.4,(.9,.95,1),r.uniform(.3,.9))
def road(c,y,col,col2):
    grad(c,-900,y,2900,1400,(0,col),(1,col2))
def speed(c,t,al=.5,y0=200,y1=1900,n=22,col=(1,1,1),v=4200):
    r=random.Random(8)
    for i in range(n):
        y=r.uniform(y0,y1);l=r.uniform(200,600);x=1500-((t*v*r.uniform(.7,1.2)+r.uniform(0,2600))%2600);line(c,[(x,y),(x+l,y)],r.uniform(3,8),col+() if 0 else col,5,0)
def wallrow(c,t,v,y,h,col): 
    o=(t*v)%150;c.save();c.translate(-o,0);wall(c,-300,1800,y,h,col,True,7);c.restore()
def s_hook(c,t,u,d):
    night(c);stars(c)
    with cam(c,.15,t*260): skyline(c,1180,3,hx('173344'),200,520,hx('d99a3c'))
    haze(c,700,700,hx('6fb0ae'),.35)
    z=1.05+1.25*ss(.75,1.45,t);ox,oy=540-305*1.02,1330-140
    with cam(c,1,0,0,z,ox if t>0 else 540,oy):
        wallrow(c,t,900,1230,330,hx('5d7f86'));road(c,1225,hx('35444f'),hx('151c26'))
        for k in range(8): x=k*420-((t*1500)%420)-300;poly(c,[(x,1490),(x+190,1490),(x+165,1520),(x-30,1520)]);c.set_source_rgb(*hx('c9c3a6'));c.fill()
        g=C.LinearGradient(1000,0,1700,0);g.add_color_stop_rgba(0,1,.9,.6,.6);g.add_color_stop_rgba(1,1,.9,.6,0);poly(c,[(1000,1180),(1800,1080),(1800,1420),(1000,1215)]);c.set_source(g);c.fill()
        car(c,540,1350,1.02,t,16,screen=False,flat=1,cut=back(.35,.7,t) if t>.35 else 0,driver=dict(look=(.8,.0) if t<.5 else (-.9,.1),brow=.6,mouth='grit',sweat=1,t=t,lid=.1),oma=True,bricks=25,eyes=dict(look=(-.5+1.2*(t>1.5),.1),lid=1 if 1.3<t<1.38 else .05))
def s_grenze(c,t,u,d):
    night(c);stars(c);z=1+.28*u
    with cam(c,.3,0,0,z): skyline(c,1130,5,hx('1a3a4b'),150,400,hx('d99a3c'));
    with cam(c,.5,0,0,z): tower(c,900,1160,1.15,hx('2b4b58'),hx('ffe9a0'),2.75+.2*math.sin(t*1.3));wall(c,-400,170,1180,300,hx('547680'),sd=21);wall(c,930,1500,1180,300,hx('547680'),sd=22)
    haze(c,800,600,hx('7fc0ba'),.4)
    with cam(c,.8,0,0,z):
        road(c,1165,hx('3c505a'),hx('141b25'))
        for k in range(5): q=(k+1-(t*1.2)%1)/5;q=q*q;y=1170+q*700;poly(c,[(540-8-q*26,y),(540+8+q*26,y),(540+8+q*40,y+20+90*q),(540-8-q*40,y+20+90*q)]);c.set_source_rgb(*hx('c9c3a6'));c.fill()
        for x,f in((250,1),(850,-1)):
            legs(c,x,1205,1400,.62,hx('3d4d42'))
            bust(c,x,900,.62,'wache',flip=f,look=(.1,.1),brow=-1,lid=.35,mouth='line')
        shape(c,[(60,980),(120,980),(120,1290),(60,1290)],hx('d8d2c2'),8,sm=False);shape(c,[(960,980),(1020,980),(1020,1290),(960,1290)],hx('d8d2c2'),8,sm=False);barrier(c,40,1040,1120,62)
    with cam(c,1.5,0,0,z):
        g=C.LinearGradient(0,1560,0,1900);R=hx('b32622');shape(c,[(-200,2300),(-160,1790),(120,1640),(540,1600),(960,1640),(1240,1790),(1280,2300)],R,10,shade=(0,40));line(c,[(170,1690),(540,1645),(910,1690)],7,hx('ee8d80'))
def s_berlin(c,t,u,d):
    grad(c,-600,-400,2300,2700,(0,hx('5d7f8c')),(.5,hx('b9c9b6')),(.66,hx('ead9a8')),(1,hx('58626a')));p=-150+300*u
    ell(c,760,620,120,120,hx('fbe9b6'),.8)
    with cam(c,.2,p): skyline(c,1120,11,hx('8aa5a4'),260,560)
    with cam(c,.45,p): skyline(c,1180,12,hx('5f8088'),160,430,hx('f0cf7c'));tower(c,860,1200,1.3,hx('46626c'))
    haze(c,850,500,hx('f4e3b4'),.5)
    with cam(c,1,p):
        road(c,1240,hx('a49a82'),hx('5d5850'));wall(c,-500,1700,1330,420,hx('a9b3a6'),sd=31)
    with cam(c,1.6,p): 
        for x in(-160,620,1400): shape(c,[(x,1500),(x+26,1500),(x+26,2100),(x,2100)],hx('2b2a33'),7,sm=False);
        line(c,[(-400,1560),(1700,1560)],8);line(c,[(-400,1680),(1700,1680)],8)
    k=back(.5,.8,t);c.save();c.translate(540,400);c.rotate(-.05);c.scale(k,k);txt(c,'BERLIN 1963',0,0,170,hx('ffd23c'),'Anton',34);c.restore()
def s_ring(c,t,u,d):
    grad(c,-600,-400,2300,2700,(0,hx('e6a13d')),(.6,hx('f3cf7a')),(1,hx('a85a33')));z=1+.12*u
    with cam(c,.3,0,0,z): skyline(c,1500,15,hx('cf8a3a'),300,640,hx('fbe3a0'))
    glow(c,540,900,900,(1,.95,.7),.5)
    with cam(c,1,0,0,z):
        bust(c,480,830,2.25,'heinz',look=(.55,.75),lid=.22,brow=.5,mouth='smile')
        y=1330-30*back(.1,.4,t);hand(c,690,y+90,-.5,1.7);shape(c,[(640,y-20),(820,y-50),(835,y+60),(655,y+90)],hx('6d1f3a'),8,sm=False,sd=33,shade=(0,-20));shape(c,[(640,y-20),(625,y-130),(800,y-165),(820,y-50)],hx('8c2c4c'),8,sm=False,sd=34);q=circ(728,y-70,33,36);line(c,q+[q[0]],22,INK,35);line(c,q+[q[0]],12,hx('ffd23c'),35)
        k=.5+.5*math.sin(t*9);[line(c,[(728+18*math.cos(a)*(1+k*.3),y-112+18*math.sin(a)),(728+46*math.cos(a)*(1+k*.5),y-112+46*math.sin(a))],7,(1,1,.95),36) for a in np.arange(0,6.28,.785)]
def s_mauer(c,t,u,d):
    z=1.5-.42*ss(0,1.7,t);east=ss(.1,.6,t)
    c.save();c.rectangle(0,0,540,H);c.clip();grad(c,0,0,540,H,(0,hx('e6a13d')),(.7,hx('f3cf7a')),(1,hx('8a5136')));skyline(c,1250,41,hx('cf8a3a'),200,480,hx('fbe3a0'));c.restore()
    c.save();c.rectangle(540,0,540,H);c.clip();grad(c,540,0,540,H,(0,hx('14303f')),(.7,hx('3f7a80')),(1,hx('16303d')));skyline(c,1250,42,hx('1f4655'),200,480,hx('d99a3c'));tower(c,960,1260,1.25,hx('2b4b58'),hx('ffe9a0'),2.6+.25*math.sin(t*1.5));c.restore()
    with cam(c,1,0,0,z,540,1000):
        legs(c,215,1590,1900,1.1,hx('2c3442'));legs(c,872,1590,1900,.9,hx('1f4a54'));bust(c,215,1010,1.15,'heinz',look=(.9,-.1),brow=.9,mouth='line',lid=.25);bust(c,872,1030,1.1,'marg',flip=-1,look=(.9,-.1),brow=.9,mouth='wobble' if t>1.6 else 'line',lid=.22)
        w=hx('93a39c');shape(c,[(462,470),(618,470),(618,2100),(462,2100)],w,11,sm=False,sd=43,shade=(-40,0));[line(c,[(466,y),(614,y)],6,mix(w,INK,.5),44+y) for y in(760,1060,1360,1660)]
        shape(c,[(436,430),(644,430),(644,486),(436,486)],mix(w,(1,1,1),.15),9,sm=False,sd=45)
        for dy in(40,85): line(c,[(400,430-dy),(460,424-dy),(540,434-dy),(620,424-dy),(690,430-dy)],5,sd=46);[(line(c,[(x-11,418-dy),(x+11,442-dy)],5,sd=47),line(c,[(x+11,418-dy),(x-11,442-dy)],5,sd=48)) for x in(440,540,640)]
def s_roller(c,t,u,d):
    grad(c,-600,-400,2300,2700,(0,hx('6b8f98')),(.55,hx('c5d0b4')),(1,hx('6b675c')));p=60*u;z=1+.12*u
    with cam(c,.3,p,0,z): skyline(c,1180,51,hx('86a3a3'),200,480)
    with cam(c,.5,p,0,z): wall(c,520,1700,1240,300,hx('a0aea4'),sd=52)
    haze(c,850,500,hx('f1e5bd'),.45)
    with cam(c,1,p,0,z,600,1150):
        road(c,1235,hx('9b927d'),hx('4f4a45'))
        legs(c,860,1290,1560,1,hx('3d4d42'));bust(c,860,790,1.0,'wache',flip=1 if t<1.7 else -1,look=(.2,.95) if t<2.3 else (.7,.1),lid=.5 if t<2.3 else .2,brow=-.4,mouth='line')
        shape(c,[(905,1085),(1030,1060),(1045,1165),(918,1190)],hx('2c5a46'),7,sm=False,sd=53);hand(c,930,1190,-.3,.95,CH['wache']['skin'],54,True)
        barrier(c,560,1500,1185,56);shape(c,[(1010,1150),(1080,1150),(1080,1500),(1010,1500)],hx('d8d2c2'),8,sm=False,sd=55)
        scooter(c,300,1510,1.55)
        bust(c,265,850,1.02,'heinz',look=(.95,.35) if int(t*1.6)%2 else (.9,-.4),brow=.6,mouth='o' if t>.6 else 'line',sweat=t>.4,t=t,lid=.12)
        a=back(.15,.5,t);
        if t>.15: x=640;ytop=1520-320*a;shape(c,[(x-20,ytop),(x+20,ytop),(x+20,1520),(x-20,1520)],hx('ffd23c'),6,sm=False,sd=56);[line(c,[(x-20,yy),(x+(4 if i%2 else -4),yy)],4,sd=57) for i,yy in enumerate(range(1500,int(ytop)+8,-28))];hand(c,600,1470,-.1,.85,SK,58,True)
def s_m95(c,t,u,d):
    grad(c,-600,-400,2300,2700,(0,hx('6b8f98')),(.5,hx('c5d0b4')),(1,hx('6b675c')));z=1+.07*u
    with cam(c,.4,0,0,z): skyline(c,1250,61,hx('86a3a3'),300,640);wall(c,-300,1500,1330,330,hx('a0aea4'),sd=62)
    haze(c,900,500,hx('f1e5bd'),.5)
    with cam(c,1,0,0,z): road(c,1440,hx('9b927d'),hx('4f4a45'));barrier(c,-60,1140,760,120,sd=63);dim(c,400,826,1440,'95 cm',back(.05,.4,t),lx=270,size=190)
def garage(c,z,u):
    grad(c,-600,-400,2300,2700,(0,hx('7c3f2c')),(.6,hx('d98b45')),(1,hx('7a4630')))
    with cam(c,.4,0,0,z):
        for y in range(300,1300,86): line(c,[(-300,y),(1400,y)],4,hx('9c5434'),y)
        shape(c,[(110,420),(560,420),(560,800),(110,800)],hx('f7dfa0'),9,sm=False,sd=71);line(c,[(335,420),(335,800)],8);line(c,[(110,610),(560,610)],8)
        shape(c,[(650,500),(1000,500),(1000,560),(650,560)],hx('4b2a24'),8,sm=False,sd=72)
        for i,x in enumerate((690,770,850,930)): line(c,[(x,560),(x,690+20*(i%2))],16,hx('3a2c33'),73);line(c,[(x-18,700+20*(i%2)),(x+18,700+20*(i%2))],20,hx('3a2c33'),74)
    poly(c,[(330,420),(560,420),(1100,1500),(300,1500)]);c.set_source_rgba(1,.92,.6,.17);c.fill()
def s_auto(c,t,u,d):
    z=1+.08*u;garage(c,z,u)
    with cam(c,1,0,0,z):
        road(c,1330,hx('8d5238'),hx('3f2420'));x=540+1000*(1-ss(0,.65,t))**2
        bust(c,820,860,.95,'heinz',flip=-1,look=(.6,.7),brow=.5,mouth='smile' if t>.8 else 'o',lid=.15)
        car(c,x,1500,1.06,t,-14*(1-ss(0,.7,t)),screen=True,flat=0)
        k=back(.7,.95,t);
        if t>.7: [line(c,[(330+60*math.cos(a),1235+60*math.sin(a)),(330+(60+55*k)*math.cos(a),1235+(60+55*k)*math.sin(a))],9,(1,1,.9),int(a*9)) for a in(3.6,4.2,4.8)]
def s_ab(c,t,u,d):
    z=1.12;garage(c,z,u);k=ss(.1,.85,t);f=ss(.9,1.35,t)
    with cam(c,1,0,0,z,600,1400):
        road(c,1330,hx('8d5238'),hx('3f2420'));bust(c,330,830,1.0,'heinz',look=(.8,.5 if t<.8 else .95),brow=-.5,mouth='grit',lid=.15)
        car(c,540,1500,1.06,t,0,screen=False,flat=f)
        c.save();c.translate(650+420*k,1230-520*k);c.rotate(2.6*k);c.move_to(-10,0);c.line_to(-64,-132);c.line_to(-46,-135);c.line_to(16,0);c.close_path();c.set_source_rgba(.8,.95,1,.6);c.fill();line(c,[(0,0),(-60,-135)],12,hx('e3e7ec'),75);line(c,[(8,0),(-52,-137)],5,INK,76);c.restore()
        if t<.3: hand(c,620,1180,-.7,1.1,SK,77)
        if t>.88:
            for wx in(230,850):
                for i in range(6): q=((t-.88)*1.9+i/6)%1;ell(c,wx-90-q*190,1470-q*70+(i%3)*18,16+46*q,14+36*q,(1,.95,.85),.75*(1-q));
def s_m90(c,t,u,d):
    z=1+.06*u;garage(c,z,u)
    with cam(c,1,0,0,z):
        road(c,1330,hx('8d5238'),hx('3f2420'));car(c,540,1500,1.06,t,0,screen=False,flat=1)
        dim(c,600,1500-206*1.06,1500,None,back(.05,.35,t));k=back(.15,.5,t);c.save();c.translate(540,1090);c.scale(k,k);txt(c,'90 cm',0,0,250,hx('ffd23c'),'Anton',36);c.restore()
def s_versteck(c,t,u,d):
    sp=ST['versteck'];b=next(a for a,_,q in CAPS if q=='Ihre Mutter')-sp[0]
    grad(c,-600,-400,2300,2700,(0,hx('0e1d30')),(.6,hx('27505c')),(1,hx('101c28')))
    q=ss(b-.1,b+.5,t);z=1.55+.75*q;ox=540+(-20-300*q)*1
    c.save();c.translate(540,1000);c.scale(z,z);c.translate(-(540-85*1.06*(1-q)-310*1.06*q),-(1500-130*1.06))
    wall(c,-200,1300,1400,420,hx('45656e'),sd=81);road(c,1395,hx('2f3f4a'),hx('10161f'))
    n=min(25,max(0,(t-b-1.2)*16))
    car(c,540,1500,1.06,t,0,screen=False,flat=1,cut=ss(b-.1,b+.3,t) if t>b-.1 else 0,marg=True,oma=t>b-.1,bricks=n,eyes=dict(look=(.8*math.sin(t*3),.1),lid=1 if (t%1.7)<.09 else .05,brow=.9,mouth='wobble' if t<b+2.3 else 'o'))
    c.restore()
def s_kugeln(c,t,u,d):
    night(c);z=1+.15*u
    with cam(c,.4,0,0,z): skyline(c,1400,91,hx('173344'),300,600,hx('d99a3c'));tower(c,240,1420,1.5,hx('2b4b58'),hx('ffe9a0'),.3+.25*math.sin(t*2))
    haze(c,800,700,hx('7fc0ba'),.4)
    with cam(c,1,0,0,z):
        bust(c,620,800,2.0,'wache',flip=-1,look=(.6,.05),brow=-1,lid=.45,mouth='line')
        c.save();c.translate(560,1390);c.rotate(-.1);G=hx('2a2d36');shape(c,[(-470,-26),(-150,-30),(-150,10),(-470,8)],G,8,sm=False,sd=92);shape(c,[(-170,-62),(250,-66),(262,40),(-170,44)],mix(G,(1,1,1),.1),9,sm=False,sd=93,shade=(0,-25));shape(c,[(250,-50),(520,-10),(530,110),(250,24)],hx('7a4327'),9,sm=False,sd=94);shape(c,circ(-20,88,92,74),mix(G,(1,1,1),.16),9,sd=95);shape(c,[(120,40),(176,40),(196,170),(140,172)],hx('7a4327'),8,sm=False,sd=96);line(c,[(-460,-30),(-460,-62)],14);c.restore()
        hand(c,330,1440,-.2,1.5,CH['wache']['skin'],97,True);hand(c,715,1440,.1,1.5,CH['wache']['skin'],98,True)
def s_nacht(c,t,u,d):
    b=next(a for a,_,q in CAPS if q=='Der Grenzer')-ST['nacht'][0]
    night(c)
    if t<b:
        stars(c);c.new_path();c.arc(800,520,92,.35,5.0);c.curve_to(760,470,790,590,886,551);c.close_path();c.set_source_rgb(*hx('f7edc4'));c.fill();z=1.1-.1*t/b
        with cam(c,.3,0,0,z): skyline(c,1230,101,hx('173344'),200,520,hx('d99a3c'));tower(c,190,1260,1.3,hx('2b4b58'),hx('ffe9a0'),-.1+.3*math.sin(t*1.5))
        haze(c,850,500,hx('7fc0ba'),.4)
        with cam(c,1,0,0,z):
            wall(c,-300,1500,1330,300,hx('547680'),sd=102);road(c,1325,hx('35444f'),hx('10161f'));x=120+330*t/b
            g=C.LinearGradient(x+300,0,x+1000,0);g.add_color_stop_rgba(0,1,.9,.6,.6);g.add_color_stop_rgba(1,1,.9,.6,0);poly(c,[(x+300,1425),(x+1100,1300),(x+1100,1620),(x+300,1450)]);c.set_source(g);c.fill()
            car(c,x,1560,.78,t,7,screen=False,flat=1,driver=dict(look=(.8,0),brow=.5,mouth='line',lid=.15))
    else:
        q=t-b;z=1+.1*q
        with cam(c,.4,0,0,z): skyline(c,1300,103,hx('173344'),300,600,hx('d99a3c'));tower(c,180,1300,1.4,hx('2b4b58'),hx('ffe9a0'),-.2)
        haze(c,800,700,hx('7fc0ba'),.4)
        with cam(c,1,0,0,z):
            barrier(c,-100,460,1150,54);bust(c,640,790,1.75,'wache',flip=-1,look=(.5,.5),brow=-.8,lid=.42,mouth='o' if int(q*7)%2 and q<1.5 else 'line')
            a=.22*math.sin(q*9);line(c,[(820,1420),(930,1230),(900+90*a,1040)],120,INK,104);line(c,[(820,1420),(930,1230),(900+90*a,1040)],100,CH['wache']['coat'],104);hand(c,900+100*a,985,-1.4+a,1.45,CH['wache']['skin'],105)
            head(c,130,1600,1.5,'heinz',look=(.8,-.9),brow=.8,mouth='wobble',sweat=1,t=t,lid=.1)
def s_gas(c,t,u,d):
    night(c);k=ss(.25,.4,t);z=1.0+.25*k+.06*u
    if k>0: speed(c,t,y0=0,y1=1920,n=40,col=hx('8fd0cb'))
    glow(c,540,950,800,hx('ffb04a'),.25+.3*k)
    with cam(c,1,0,0,z,540,900):
        sh=5*k;c.translate(sh*math.sin(t*90),sh*math.cos(t*77));bust(c,500,900,2.5,'heinz',look=(.9,0),brow=.5-1.6*k,mouth='line' if k<.5 else 'grit',lid=.1+.3*k,sweat=1,t=t,rot=.08*k)
        q=circ(760,1640,330,330,18);line(c,q+[q[0]],64,INK,121);line(c,q+[q[0]],44,hx('3b2a2a'),121);hand(c,560,1420,-.6,1.5,SK,122,True);hand(c,960,1420,.6,1.5,SK,123,True)
def s_kopf(c,t,u,d):
    night(c);f=t/d
    with cam(c,.3,t*700): skyline(c,1200,131,hx('173344'),200,520,hx('d99a3c'),-500,2600)
    haze(c,800,600,hx('7fc0ba'),.35);road(c,1290,hx('35444f'),hx('10161f'));speed(c,t,y0=500,y1=1280,n=16,col=hx('6fb0ae'));speed(c,t,y0=1560,y1=1900,n=8,col=hx('6d7f86'))
    bx=1650-1750*f
    c.save();c.translate(5*math.sin(t*80),5*math.cos(t*71))
    bust(c,bx+230,740,.95,'wache',flip=-1,look=(.8,.6),brow=1,lid=0,mouth='o')
    car(c,430,1510,1.12,t,26,screen=False,flat=1,duck=ss(.15,.5,t),driver=dict(look=(.8,.2),brow=-.7,mouth='grit',lid=.1))
    y=1510-1.12*243-26;barrier(c,bx,bx+900,y,50,sd=132);shape(c,[(bx+420,y-60),(bx+490,y-60),(bx+490,1530),(bx+420,1530)],hx('d8d2c2'),8,sm=False,sd=133);c.restore()
def s_luft(c,t,u,d):
    night(c);z=1.02+.08*u;glow(c,540,900,900,hx('7fc0ba'),.35);r=t*50
    with cam(c,1,0,0,z,540,960):
        barrier(c,-100,1200,700,190,sd=141)
        R=hx('d32f2a');sl=r
        c.save();c.translate(-sl,0);shape(c,[(-300,1260),(-100,1010),(200,985),(330,1120),(520,1180),(800,1120),(900,975),(1150,965),(1500,1000),(1600,1300),(1500,2300),(-300,2300)],R,12,sd=142,shade=(0,46));line(c,[(-60,1050),(180,1025)],9,hx('f08a80'));line(c,[(930,1010),(1140,1000),(1400,1030)],9,hx('f08a80'))
        head(c,560,1075,1.5,'heinz',look=(.1,-.95),brow=1,mouth='grit',rot=1.12,sweat=0,lid=0);shape(c,[(330,1130),(420,1190),(560,1225),(720,1190),(820,1125),(900,1300),(300,1300)],R,0,sd=143);line(c,[(330,1130),(420,1190),(560,1225),(720,1190),(820,1125)],12,sd=143);c.restore()
        k=back(.02,.3,t);dim(c,200,800,985,None,k);k=back(.08,.35,t);c.save();c.translate(760,560);c.rotate(-.05);c.scale(k,k);txt(c,'5 cm',0,0,260,hx('ffd23c'),'Anton',38);c.restore()
def s_west(c,t,u,d):
    grad(c,-600,-400,2300,2700,(0,hx('e08a3c')),(.55,hx('f8d483')),(.72,hx('f6c06c')),(1,hx('8c4c35')));z=1.0+.1*u
    ell(c,540,880,230,230,hx('fff2c4'))
    with cam(c,.35,0,0,z): skyline(c,1230,151,hx('c9783a'),160,420,hx('ffeab0'))
    haze(c,900,500,hx('fff0c0'),.5)
    with cam(c,1,0,0,z,540,1150):
        road(c,1260,hx('b97848'),hx('5d3429'))
        [line(c,[(-400,y),(130,y)],16,hx('4a2c28'),152) for y in(1530,1500)]
        b=ss(0,.35,t);x=540-500*(1-b);k=back(.35,.7,t)
        c.save();c.rectangle(-500,-500,2500,1500+420);c.clip()
        if t>.35: bust(c,790,1010+260*(1-k),.95,'marg',flip=-1,look=(.8,0),brow=.4,mouth='smile',lid=.15+.85*(1.5<t<1.6));bust(c,235,1030+260*(1-k),.9,'oma',look=(.5,-.2),brow=.6,mouth='smile' if t>1.5 else 'o',lid=.1)
        bust(c,500,960,1.0,'heinz',look=(.8,0) if t>1.2 else (.3,.1),brow=.5,mouth='smile' if t>.9 else 'o',lid=.2) if t>.3 else None
        c.restore()
        car(c,x,1530,1.1,t,12*(1-b),screen=False,flat=1)
        if t>1.5:
            for i in range(7): q=((t-1.5)*.5+i/7)%1;xx=200+i*115+30*math.sin(q*7+i);yy=900-560*q;s=.5+.5*(i%3)/2;c.save();c.translate(xx,yy);c.scale(s,s);c.new_path();c.move_to(0,30);c.curve_to(-70,-20,-35,-66,0,-30);c.curve_to(35,-66,70,-20,0,30);c.set_source_rgba(*hx('d8322e'),1-q**3);c.fill_preserve();c.set_source_rgba(*INK,1-q**3);c.set_line_width(7);c.stroke();c.restore()
def s_gitter(c,t,u,d):
    b=next(a for a,_,q in CAPS if q.startswith('Gitter'))-ST['gitter'][0]
    grad(c,-600,-400,2300,2700,(0,hx('4c6a74')),(.5,hx('a6b8a8')),(1,hx('4a4a48')));z=1+.1*u
    with cam(c,.35,0,0,z): skyline(c,1180,161,hx('74908f'),200,480);tower(c,860,1230,1.35,hx('46626c'))
    haze(c,850,500,hx('dfe0c4'),.45)
    with cam(c,1,0,0,z):
        wall(c,-400,120,1300,330,hx('93a39c'),sd=162);road(c,1290,hx('8a8474'),hx('45423f'))
        legs(c,330,1270,1570,1,hx('3d4d42'));legs(c,760,1270,1570,.95,hx('3d4d42'));bust(c,330,770,1.0,'wache',look=(.8,.7) if t<b else (.1,.0),brow=-.7,lid=.4,mouth='line');bust(c,760,790,.95,'wache',flip=-1,look=(.8,.7) if t<b else (.1,0),brow=-.4 if t<b+.5 else 1,lid=.35,mouth='line' if t<b+.6 else 'wobble')
        g=min(max((t-b+.95)/1.5,0),1);y=1210+(6*math.sin(t*70)*(0<g<1))
        barrier(c,60,1020,y,66,bars=g,sd=163);shape(c,[(6,1120),(78,1120),(78,1600),(6,1600)],hx('d8d2c2'),9,sm=False,sd=164);shape(c,[(1002,1120),(1074,1120),(1074,1600),(1002,1600)],hx('d8d2c2'),9,sm=False,sd=165)
exec(open('newscenes.py').read())
F={k[2:]:v for k,v in list(globals().items()) if k.startswith('s_')}
rr=np.random.default_rng(0);GR=[cv2.resize(rr.normal(0,1,(960,540)).astype('f4'),(W,H)) for _ in range(5)]
GP=[cv2.merge([np.clip(g*6,0,40).astype('u1')]*3+[np.zeros((H,W),'u1')]) for g in GR];GM=[cv2.merge([np.clip(-g*6,0,40).astype('u1')]*3+[np.zeros((H,W),'u1')]) for g in GR]
VG=C.RadialGradient(540,900,560,540,960,1320);VG.add_color_stop_rgba(0,.04,.02,.1,0);VG.add_color_stop_rgba(1,.04,.02,.1,.55)
def caption(c,t):
    for i,(a,b,q) in enumerate(CAPS):
        if i==0: a=0
        if a<=t<b:
            if q in('Berlin,','1963.','5 Zentimeter','Luft.','95 Zentimeter.','90 Zentimeter.'): return
            k=.86+.14*back(a,a+.12,t);c.save();c.translate(540,345);c.scale(k,k);c.select_font_face('Poppins',C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD);c.set_font_size(112);w=c.text_extents(q)[2];txt(c,q,0,0,min(112,112*940/w),hx('ffc928'),'Poppins',26);c.restore();return
def render(f):
    t=f/30;art.BO[0]=f//4
    s=C.ImageSurface(C.FORMAT_RGB24,W,H);c=C.Context(s)
    k,a,b,e=next((x for x in S if x[1]<=t<x[2]),S[0] if t<S[0][1] else S[-1]);tt=max(t-a,0);F[k](c,tt,min(tt/(b-a),1),b-a)
    c.identity_matrix();c.set_source(VG);c.paint()
    if k in('hook','lampe','plan','roller'): badge(c)
    caption(c,t);s.flush()
    m=np.frombuffer(s.get_data(),'u1').reshape(H,W,4).copy();g=(f//2)%5;return cv2.subtract(cv2.add(m,GP[g]),GM[g])
if __name__=='__main__':
    if sys.argv[1]=='still':
        fs=[float(x) for x in sys.argv[3:]];im=[cv2.resize(render(int(q*30))[:,:,:3],(360,640),interpolation=cv2.INTER_AREA) for q in fs]
        while len(im)%5: im.append(im[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(im[i:i+5]) for i in range(0,len(im),5)]))
    else:
        cv2.setNumThreads(1);a,b=int(sys.argv[1]),min(int(sys.argv[2]),N);o=f'p{a:05d}.mp4'
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-threads','1','-pix_fmt','yuv420p','tmp_'+o],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(render(f).tobytes())
        p.stdin.close();assert p.wait()==0;os.rename('tmp_'+o,o)
