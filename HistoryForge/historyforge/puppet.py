"""Original vector-style 2D sets and articulated actors, rendered without images.

The camera is fixed. Limbs, tools, transferred objects and drawn/built surfaces
change independently. Actions are selected by a bounded narration storyboard.
"""
from .runtime import windows_font
import math
from PIL import Image, ImageDraw, ImageFont

INK = '#253e42'
PAPER = '#f5ecda'
GOLD = '#d6a24d'
TEAL = '#386c6a'
RUST = '#b7674c'
SKIN = '#bb825b'


def mix(a,b,p):
    return a+(b-a)*p


class Canvas:
    """Draw at 1.5x resolution, downsample once for smooth outlines."""
    scale = 1.5
    fonts = {}

    def __init__(self):
        self.image = Image.new('RGB',(1920,1080),PAPER)
        self.draw = ImageDraw.Draw(self.image)

    def coords(self,points):
        return tuple(round(v*self.scale) for v in points)

    def rect(self,box,fill,outline=None,width=1):
        self.draw.rectangle(self.coords(box),fill,outline,width=round(width*self.scale))

    def ellipse(self,box,fill,outline=None,width=1):
        self.draw.ellipse(self.coords(box),fill,outline,width=round(width*self.scale))

    def poly(self,points,fill,outline=None,width=1):
        p=[self.coords(x) for x in points]
        self.draw.polygon(p,fill)
        if outline:
            self.draw.line(p+[p[0]],fill=outline,width=round(width*self.scale),joint='curve')

    def line(self,points,fill,width=2):
        self.draw.line([self.coords(x) for x in points],fill=fill,width=round(width*self.scale),joint='curve')

    def text(self,xy,value,size=20,fill=INK,bold=False,anchor=None):
        key=(size,bold)
        if key not in self.fonts:
            self.fonts[key]=ImageFont.truetype(str(windows_font('arialbd.ttf' if bold else 'arial.ttf')),round(size*self.scale))
        self.draw.text(self.coords(xy),value,font=self.fonts[key],fill=fill,anchor=anchor)

    def finish(self):
        return self.image.resize((1280,720),Image.Resampling.LANCZOS)


def actor(c,x,y,t,*,s=1,pose='walk',f=1,color=TEAL):
    """Feet are rooted at y; return the animated front hand for attached props."""
    phase=t*5
    stride=math.sin(phase) if pose=='walk' else .08*math.sin(phase)
    bob=abs(math.cos(phase))*3*s if pose=='walk' else math.sin(t*2)*1.2*s
    def p(dx,dy): return (x+dx*s*f,y+dy*s-bob)
    c.ellipse((x-43*s,y-9,x+43*s,y+9),'#b5ae97')
    for side in (-1,1):
        hip=p(side*10,-77)
        knee=p(side*12+side*stride*20,-40)
        foot=p(side*12+side*stride*34,-3)
        c.line([hip,knee,foot],INK,15*s)
        c.line([hip,knee,foot],'#dbd0ad',10*s)
        c.line([foot,(foot[0]+f*14*s,foot[1])],INK,7*s)
    c.poly([p(-22,-151),p(22,-151),p(31,-72),p(-31,-72)],color,INK,2)
    c.line([p(-27,-95),p(27,-95)],GOLD,6*s)
    c.line([p(0,-148),p(0,-100)],'#e6d9b4',2*s)
    c.rect((x-7*s,y-166*s-bob,x+7*s,y-147*s-bob),SKIN)
    # Back arm has its own opposite swing.
    c.line([p(-18,-145),p(-30-stride*12,-120),p(-27-stride*27,-96)],INK,12*s)
    c.line([p(-18,-145),p(-30-stride*12,-120)],color,9*s)
    c.line([p(-30-stride*12,-120),p(-27-stride*27,-96)],SKIN,8*s)
    if pose=='walk':
        elbow,hand=p(29+stride*13,-121),p(27+stride*28,-98)
    elif pose=='paint':
        elbow,hand=p(45,-126),p(77,-155+23*math.sin(t*3))
    elif pose in ('hammer','carve'):
        lift=max(0,math.sin(t*7))
        elbow,hand=p(43,-144-10*lift),p(66,-145-55*lift)
    elif pose=='point':
        elbow,hand=p(43,-162),p(77,-186+6*math.sin(t*2))
    elif pose=='lift':
        lift=(1-math.cos(t*2))/2
        elbow,hand=p(40,-130-20*lift),p(73,-145-60*lift)
    else:
        elbow,hand=p(43,-120),p(73,-145+9*math.sin(t*2))
    c.line([p(18,-146),elbow,hand],INK,13*s)
    c.line([p(18,-146),elbow],color,10*s)
    c.line([elbow,hand],SKIN,9*s)
    c.ellipse((hand[0]-5*s,hand[1]-5*s,hand[0]+5*s,hand[1]+5*s),SKIN)
    c.ellipse((x-21*s,y-207*s-bob,x+21*s,y-165*s-bob),SKIN,INK,2)
    # Turban, eye, nose and a short beard; anonymous illustrative figures.
    c.ellipse((x-25*s,y-212*s-bob,x+23*s,y-187*s-bob),'#e9d6a5',INK,2)
    c.line([p(-20,-202),p(15,-190)],GOLD,3*s)
    eye=p(11,-181)
    c.ellipse((eye[0]-2*s,eye[1]-2*s,eye[0]+2*s,eye[1]+2*s),INK)
    c.poly([p(19,-180),p(26,-175),p(18,-173)],SKIN,INK)
    c.line([p(3,-169),p(16,-169)],INK,3*s)
    return hand


def tree(c,x,y,s=1):
    c.line([(x,y),(x-5*s,y-86*s)],'#796a48',9*s)
    for dx,dy,r in [(-25,-105,36),(21,-109,39),(0,-142,32)]:
        c.ellipse((x+(dx-r)*s,y+(dy-r)*s,x+(dx+r)*s,y+(dy+r)*s),'#73856a')


def palace(c,x,ground,w=230,h=220,flagtime=0):
    c.rect((x-w/2,ground-h*.68,x+w/2,ground),'#c69c73',INK,2)
    c.rect((x-w*.58,ground-h*.74,x+w*.58,ground-h*.64),'#e0bb89',INK,2)
    for side in (-1,1):
        a=x+side*w*.41
        c.rect((a-w*.10,ground-h,a+w*.10,ground),'#d8b184',INK,2)
        c.ellipse((a-w*.12,ground-h-w*.12,a+w*.12,ground-h+w*.05),TEAL,INK,2)
        c.line([(a,ground-h-10),(a,ground-h-43)],INK,2)
        c.poly([(a,ground-h-43),(a+27,ground-h-39+4*math.sin(flagtime*4)),(a,ground-h-28)],RUST)
    # Arch opening and small geometric windows.
    c.ellipse((x-w*.18,ground-h*.57,x+w*.18,ground-h*.22),INK)
    c.rect((x-w*.18,ground-h*.4,x+w*.18,ground),INK)
    for offset in (-.31,.31):
        c.rect((x+w*offset-6,ground-h*.49,x+w*offset+6,ground-h*.30),TEAL)
    c.line([(x-w*.58,ground),(x+w*.58,ground)],'#f3d29b',6)


class PuppetScene:
    def __init__(self,scene,entry,beats,duration,index,total=4):
        self.scene,self.entry,self.beats=scene,entry,beats
        self.duration,self.index=duration,index
        self.total=total

    def frame(self,t):
        # Beat edges come from the actual synthesized waveform, never word counts.
        n=next((i for i,b in enumerate(self.beats) if t < b['start']+b['duration']),len(self.beats)-1)
        beat=self.beats[n]
        local=max(0,t-beat['start'])
        progress=min(1,local/beat['duration'])
        action=self.entry['actions'][n]
        c=Canvas()
        if action in ('walk_landscape','plateau_reveal'):
            self.landscape(c,local,progress,action)
        elif action in ('five_courts','court_life'):
            self.courts(c,local,progress,action)
        elif action in ('travel_exchange','exchange_goods'):
            self.exchange(c,local,progress,action)
        elif action=='build_arch':
            self.architecture(c,local,progress)
        else:
            self.workshop(c,local,progress,action)
        c.rect((0,0,1280,88),INK)
        c.text((38,17),'HISTORYFORGE  /  HISTORY IN MOTION',15,'#d3b77e',bold=True)
        c.text((38,42),self.scene['title'],27,PAPER,bold=True)
        c.text((1240,35),f'{self.index:02}  /  {self.total:02}',17,PAPER,anchor='ra')
        c.rect((0,590,1280,720),INK)
        # FFmpeg places the translated subtitle lines in this reserved panel.
        # Keep labels and progress out of that region; two text layers collide.
        c.text((1240,105),'ILLUSTRATIVE 2D SCENE',12,INK,anchor='ra')
        c.rect((0,714,1280*min(1,t/self.duration),720),GOLD)
        return c.finish()

    def landscape(self,c,t,p,action):
        c.rect((0,88,1280,590),'#dbdfce')
        c.ellipse((1020,120,1120,220),'#f4d792')
        for x,y in [(170,150),(570,126),(900,196)]:
            x+=t*9
            for dx,dy,r in [(0,0,24),(30,-10,34),(66,1,23)]:
                c.ellipse((x+dx-r,y+dy-r,x+dx+r,y+dy+r),'#f3efdb')
        c.poly([(0,350),(140,270),(380,275),(475,348),(650,310),(820,318),(960,247),(1170,250),(1280,335),(1280,590),(0,590)],'#92a08a')
        c.poly([(0,417),(170,339),(500,339),(625,408),(890,382),(1040,426),(1280,355),(1280,590),(0,590)],'#b39168')
        c.poly([(0,484),(130,468),(305,490),(540,473),(750,480),(1030,447),(1280,476),(1280,590),(0,590)],'#cfb584')
        c.poly([(750,388),(809,388),(900,445),(867,475),(975,535),(935,590),(823,590),(875,534),(779,475),(807,444)],'#628e87')
        for i in range(7):
            y=435+(i*24+t*16)%145
            x=845+33*math.sin(y*.05)
            c.line([(x,y),(x+35,y)],'#acbdb0',2)
        palace(c,1110,355,116,104,t)
        tree(c,74,545,.9)
        if action=='plateau_reveal':
            rise=70*min(1,p*2)
            c.poly([(325,465-rise),(660,465-rise),(723,492-rise),(382,492-rise)],'#d5b37a',INK,2)
            c.poly([(382,492-rise),(723,492-rise),(723,515),(382,540)],'#9d7051',INK,2)
            c.poly([(325,465-rise),(382,492-rise),(382,540),(325,510)],'#bf9162',INK,2)
            c.text((510,386-rise/3),'PLATEAU',23,INK,bold=True,anchor='mm')
            actor(c,245,550,t,s=.78,pose='point')
        else:
            actor(c,mix(260,580,p),550,t,s=.82)
            c.text((810,310),'SOUTH-CENTRAL INDIA',17,INK,bold=True)

    def courts(self,c,t,p,action):
        c.rect((0,88,1280,590),'#e5d9bc')
        c.rect((0,465,1280,590),'#cebc99')
        for y in range(480,590,30): c.line([(0,y),(1280,y)],'#b6a582',1)
        if action=='five_courts':
            names=['Ahmadnagar','Berar','Bidar','Bijapur','Golconda']
            for i,name in enumerate(names):
                reveal=min(1,max(0,p*3-i*.20))
                if reveal:
                    palace(c,145+i*247,444,172,70+135*reveal,t+i)
                    c.text((145+i*247,466),name,20,INK,bold=True,anchor='mt')
            actor(c,mix(110,420,p),578,t,s=.47,color=RUST)
            actor(c,mix(1130,910,p),578,t+.6,s=.48,f=-1)
        else:
            palace(c,640,463,500,300,t)
            tree(c,133,467,.85)
            tree(c,1150,467,.85)
            actor(c,mix(230,480,min(1,p*2)),555,t,s=.8,pose='walk' if p<.5 else 'point')
            hand=actor(c,850,555,t+.4,s=.8,pose='reach',f=-1,color=RUST)
            x,y=hand
            c.rect((x-22,y-10,x+22,y+15),'#eee0b8',INK,2)
            c.line([(x-13,y-3),(x+13,y-3)],RUST,2)

    def exchange(self,c,t,p,action):
        c.rect((0,88,1280,590),'#e3dfc5')
        palace(c,1040,420,270,235,t)
        c.rect((0,431,1280,590),'#cabb96')
        c.poly([(75,331),(345,331),(319,292),(103,292)],RUST,INK,2)
        for x in (94,325): c.line([(x,328),(x,502)],INK,6)
        c.rect((86,452,340,478),'#a57850',INK,2)
        for i,color in enumerate((TEAL,GOLD,RUST)):
            c.rect((110+i*66,405,159+i*66,451),color,INK,2)
            c.line([(119+i*66,410),(149+i*66,444)],PAPER,3)
        if action=='travel_exchange':
            for i in range(3):
                x=mix(400,860,p)-i*125
                actor(c,x,558,t+i*.8,s=.77,color=(TEAL,RUST,'#847447')[i])
                c.rect((x-25,448,x+14,470),'#e4cb90',INK,2)
            c.text((550,178),'ARTISTS  /  POETS  /  TRADERS',24,INK,bold=True,anchor='mm')
        else:
            left=actor(c,630,560,t,s=.92,pose='reach')
            right=actor(c,780,560,t+.6,s=.92,pose='reach',f=-1,color=RUST)
            transfer=(1-math.cos(t*1.7))/2
            x,y=mix(left[0],right[0],transfer),mix(left[1],right[1],transfer)
            c.rect((x-27,y-15,x+27,y+14),'#f1dfac',INK,2)
            for i in range(3): c.line([(x-17,y-7+i*6),(x+17,y-7+i*6)],'#a98758',2)
            c.text((650,182),'IDEAS AND TRADITIONS MEET',25,INK,bold=True,anchor='mm')

    def workshop(self,c,t,p,action):
        c.rect((0,88,1280,590),'#dfc6a0')
        for x in (38,438,838,1238): c.rect((x,90,x+10,497),'#ae895f')
        c.rect((0,503,1280,590),'#c0a37d')
        # Painter: brush position and accumulated coloured strokes share a path.
        c.line([(254,530),(278,310),(322,530)],INK,5)
        c.rect((248,324,353,468),'#f8edce',INK,3)
        hand=actor(c,168,551,t,s=.86,pose='paint')
        target=(290+27*math.sin(t*1.6),398+37*math.sin(t*3))
        for j in range(int(min(100,p*130))):
            q=j/100*6
            x,y=290+27*math.sin(q*1.6),398+37*math.sin(q*3)
            c.ellipse((x-4,y-5,x+4,y+5),(RUST,TEAL,GOLD)[j//34%3])
        c.line([hand,target],INK,3)
        c.ellipse((target[0]-4,target[1]-4,target[0]+4,target[1]+4),RUST)
        c.text((256,235),'PAINTING',22,INK,bold=True,anchor='mm')
        # Smith: arm lifts the hammer, hammer head lands on the metal.
        hand=actor(c,568,551,t,s=.85,pose='hammer',color=RUST)
        c.poly([(644,474),(714,474),(691,490),(681,509),(707,513),(707,532),(639,532),(639,513),(660,509),(651,490)],INK)
        c.ellipse((660,460,693,477),GOLD,INK,2)
        lift=max(0,math.sin(t*7))
        tip=(676-16*lift,462-106*lift)
        c.line([hand,tip],'#69583e',6)
        c.rect((tip[0]-15,tip[1]-8,tip[0]+15,tip[1]+7),'#626c68',INK,2)
        if lift<.1:
            for a in range(5):
                c.line([(676,461),(676+math.cos(a*.8)*27,461-math.sin(a*.8)*25)],'#f5d079',3)
        c.text((660,235),'METALWORK',22,INK,bold=True,anchor='mm')
        # Carver: wrist/chisel, mallet, and flying stone chips are separate objects.
        hand=actor(c,965,551,t+.4,s=.85,pose='carve',color='#82734d')
        c.rect((1062,394,1132,529),'#d8c7a4',INK,2)
        c.ellipse((1075,413,1120,474),'#b7a481',INK,2)
        c.line([(1097,421),(1097,490)],TEAL,3)
        c.line([hand,(1080,436)],INK,4)
        chip=(t*3)%1
        for k in range(4):
            x=1080+chip*(35+k*12)
            y=436-chip*38+chip*chip*110+k*4
            c.poly([(x,y),(x+7,y+2),(x+3,y+7)],'#eee0bf')
        c.text((1064,235),'STONE CARVING',22,INK,bold=True,anchor='mm')
        if action=='paint_art':
            c.line([(94,271),(378,271)],TEAL,5)

    def architecture(self,c,t,p):
        c.rect((0,88,1280,590),'#dfdfc8')
        c.rect((0,519,1280,590),'#bfa681')
        tree(c,1150,515,.95)
        c.text((640,138),'ART + ARCHITECTURE',28,INK,bold=True,anchor='mm')
        c.text((640,180),'Making the built world',18,TEAL,anchor='mm')
        # Fixed piers, then separate voussoir blocks reveal a structural arch.
        for side in (-1,1):
            for row in range(4):
                x=755+side*130
                c.rect((x-26,423+row*25,x+26,447+row*25),'#d7bc89',INK,2)
            c.rect((x-35,519,x+35,530),'#ead4a7',INK,2)
        count=min(13,int(p*19)+1)
        for i in range(count):
            a,b=math.pi+i*math.pi/13,math.pi+(i+1)*math.pi/13
            pts=[(755+r*math.cos(q),423+r*math.sin(q)) for r,q in [(156,a),(156,b),(103,b),(103,a)]]
            c.poly(pts,'#ead1a0' if i%2 else '#cba573',INK,2)
        hand=actor(c,470,552,t,s=1,pose='lift',color=RUST)
        bx,by=hand[0]+18,hand[1]-8
        c.rect((bx-22,by-13,bx+22,by+13),'#ead1a0',INK,2)
        actor(c,965,552,t,s=.77,pose='point',f=-1)
        # An actual framed painting keeps both nouns represented in the last beat.
        c.rect((100,277,287,465),RUST,INK,3)
        c.rect((111,288,276,454),'#f3e3b8',GOLD,4)
        c.poly([(118,414),(160,346),(191,391),(218,359),(270,432),(118,432)],TEAL)
        c.ellipse((219,310,251,342),GOLD)
