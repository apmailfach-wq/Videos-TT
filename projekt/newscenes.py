def badge(c):
    c.save();c.translate(150,175);c.rotate(-.04);txt(c,'1963',0,0,78,hx('f3ead2'),'Anton',14);c.restore()
def bricks(c,pts,s,sd):
    for i,(x,y,a) in enumerate(pts):
        c.save();c.translate(x,y);c.rotate(a);c.scale(s,s);shape(c,[(-60,-26),(60,-26),(60,26),(-60,26)],hx('b8573a'),6,sm=False,sd=sd+i,shade=(0,-10));[ell(c,dx,0,9,7,hx('7a3424')) for dx in(-30,0,30)];c.restore()
def s_hook(c,t,u,d):
    grad(c,-600,-400,2300,2700,(0,hx('1a0f1c')),(.5,hx('2a1a26')),(1,hx('120a12')))
    z=1.0+.06*t;sh=3*math.sin(t*41)*(t>.15)
    with cam(c,1,sh,0,z,540,1050):
        glow(c,540,1050,900,hx('ffa548'),.32)
        # crouched body
        shape(c,[(120,2000),(160,1450),(330,1330),(540,1300),(760,1330),(930,1460),(980,2000)],CH['oma']['coat'],9,sd=301,shade=(26,-16))
        line(c,[(330,1450),(420,1600),(540,1480)],7,sd=302)
        head(c,540,980,3.15,'oma',look=(.25+.35*ss(1.0,1.3,t),-.15),lid=0 if not(.62<t<.7) else 1,brow=1,mouth='o',sweat=1,t=t*1.4,rot=-.05)
        # hand over mouth
        hand(c,610,1300,-1.7,1.95,CH['oma']['skin'],303)
        hand(c,720,1290,-1.5,1.9,CH['oma']['skin'],304)
        bricks(c,[(150,1720,.1),(130,1630,-.05),(260,1790,0),(920,1700,-.08),(960,1790,.06),(820,1800,0)],1.35,310)
        # flashlight slit sweeping over her eyes
        if t>.35:
            xx=-500+1900*ss(.35,1.6,t);g=C.LinearGradient(xx-160,0,xx+160,0);g.add_color_stop_rgba(0,1,.95,.75,0);g.add_color_stop_rgba(.5,1,.95,.75,.42);g.add_color_stop_rgba(1,1,.95,.75,0)
            poly(c,[(xx-160,0),(xx+160,0),(xx+260,2000),(xx-60,2000)]);c.set_source(g);c.fill()
    # cutaway trunk frame (red car body) with yellow edge
    R=hx('d32f2a');hole=[(70,640),(300,560),(780,560),(1010,650),(1020,1500),(1000,1880),(80,1880),(60,1500)]
    c.save();c.set_fill_rule(C.FILL_RULE_EVEN_ODD);q=jit(hole,1.3,320);curve(c,q);c.rectangle(-50,-50,1200,2100);c.set_source_rgb(*R);c.fill();c.restore()
    grad(c,-50,-50,1200,260,(0,hx('8a1a18')),(1,R))
    line(c,[(60,250),(1020,240)],6,mix(R,(1,1,1),.5),321);line(c,q+[q[0]],12,INK,322);line(c,q+[q[0]],6,hx('f5c33b'),323)
    shape(c,[(-40,1890),(1120,1890),(1120,1990),(-40,1990)],mix(R,INK,.3),8,sm=False,sd=324)
def s_lampe(c,t,u,d):
    night(c);stars(c);z=1+.12*u
    with cam(c,.3,0,0,z): skyline(c,1150,5,hx('1a3a4b'),150,400,hx('d99a3c'))
    with cam(c,.5,0,0,z): tower(c,170,1180,1.15,hx('2b4b58'),hx('ffe9a0'),.2+.25*math.sin(t*1.3));wall(c,-400,1500,1200,280,hx('547680'),sd=201)
    haze(c,850,600,hx('7fc0ba'),.4)
    with cam(c,1,0,0,z,450,1400):
        road(c,1190,hx('3c505a'),hx('141b25'))
        car(c,430,1560,.92,t,0,screen=False,flat=1,cut=1,oma=True,bricks=25,driver=dict(look=(.9,-.1),brow=.8,mouth='grit',sweat=1,t=t,lid=.1),eyes=dict(look=(.9,-.2),lid=0,brow=1,mouth='o'))
        k=ss(0,d,t);gx=1020-200*k;gs=.82+.22*k;step=abs(math.sin(t*7))*14*(k<1)
        legs(c,gx,1150-step,1520,gs*.75,hx('3d4d42'))
        bust(c,gx,820-step,gs*.8,'wache',flip=-1,look=(-.9,.5),brow=-1,lid=.3,mouth='line')
        hx_,hy=gx-150*gs,1080-step;ang=math.pi-.42+.12*math.sin(t*3.1)
        L=1100;a1,a2=ang-.2,ang+.2
        g=C.RadialGradient(hx_,hy,0,hx_,hy,L);g.add_color_stop_rgba(0,1,.96,.75,.75);g.add_color_stop_rgba(1,1,.96,.75,0)
        c.new_path();c.move_to(hx_,hy);c.line_to(hx_+L*math.cos(a1),hy+L*math.sin(a1));c.line_to(hx_+L*math.cos(a2),hy+L*math.sin(a2));c.close_path();c.set_source(g);c.fill()
        c.save();c.translate(hx_,hy);c.rotate(ang);shape(c,[(-80,-16),(10,-22),(10,22),(-80,16)],hx('2a2d36'),6,sm=False,sd=202);shape(c,[(10,-30),(26,-30),(26,30),(10,30)],hx('fff0b8'),5,sm=False,sd=203);c.restore()
        hand(c,hx_+60,hy+20,math.pi*.15,.9*gs,CH['wache']['skin'],204,True)
def s_plan(c,t,u,d):
    grad(c,-600,-400,2300,2700,(0,hx('6b8f98')),(.55,hx('c5d0b4')),(1,hx('6b675c')));z=1+.08*u
    with cam(c,.35,0,0,z): skyline(c,1100,51,hx('86a3a3'),200,480);tower(c,880,1150,1.2,hx('46626c'))
    haze(c,800,500,hx('f1e5bd'),.45)
    with cam(c,1,0,0,z,540,1200):
        road(c,1150,hx('9b927d'),hx('4f4a45'))
        cx=560-420*(1-ss(0,.55,t))**2
        car(c,cx,1500,1.0,t,10*(t<.55),screen=False,flat=1,driver=dict(look=(.6,-.6),brow=.4,mouth='smile' if t>.9 else 'grit',lid=.1,sweat=0))
        roof=1500-1.0*218+14;by=roof-150
        shape(c,[(960,by-60),(1030,by-60),(1030,1510),(960,1510)],hx('d8d2c2'),8,sm=False,sd=211)
        barrier(c,-80,1000,by,62,sd=212)
        dim(c,700,by+31,roof,None,back(.6,.95,t))
        k=back(.75,1.1,t)
        if t>.75: c.save();c.translate(700,by-95);c.rotate(-.06);c.scale(k,k);txt(c,'5 cm',0,0,150,hx('ffd23c'),'Anton',22);c.restore()
