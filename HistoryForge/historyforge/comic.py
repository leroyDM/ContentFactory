"""Local motion-comic compositor using existing, verified illustration plates.

Panels move independently; narration beats change the shot composition. This is
a motion comic, not newly synthesized character animation or AI video diffusion.
"""
from .runtime import windows_font
import math
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

INK = '#171c26'
PAPER = '#ecdcb9'
GOLD = '#efb94f'
RED = '#a6332c'
SIZE = (1280,720)


class ComicScene:
    """Rich illustrated shots with comic gutters, ink, parallax and effects."""

    def __init__(self, image: Image.Image, scene: dict, visual: dict, beats: list,
                 duration: float, number: int, total: int = 4) -> None:
        self.scene,self.visual,self.beats=scene,visual,beats
        self.duration,self.number,self.total=duration,number,total
        self.kind=visual['animation']
        # Local compositing effects. The original hashed plate is never modified.
        base=ImageOps.fit(image.convert('RGB'),(1672,941),method=Image.Resampling.LANCZOS)
        color=ImageEnhance.Color(base.filter(ImageFilter.MedianFilter(3))).enhance(1.22)
        color=ImageEnhance.Contrast(color).enhance(1.12)
        color=ImageOps.posterize(color,5)
        edges=base.convert('L').filter(ImageFilter.FIND_EDGES).point(lambda v: max(55,255-int(v*1.4)))
        self.plate=Image.blend(color,ImageChops.multiply(color,edges.convert('RGB')),.38)
        self.fonts={}
        self.paper=Image.new('RGB',SIZE,PAPER)
        d=ImageDraw.Draw(self.paper)
        # Deterministic print texture, not random noise flickering between frames.
        for y in range(0,600,7):
            for x in range((y//7%2)*4,1280,9):
                d.ellipse((x,y,x+1,y+1),fill='#c7b48e')
        d.rectangle((0,600,1280,720),fill=INK)
        self.halftone=Image.new('RGBA',(1280,500))
        dots=ImageDraw.Draw(self.halftone)
        for y in range(0,500,9):
            for x in range((y//9%2)*4,1280,9):
                dots.ellipse((x,y,x+1,y+1),fill=(20,20,28,22))

    def font(self, size: int, italic: bool = False) -> ImageFont.FreeTypeFont:
        key=(size,italic)
        if key not in self.fonts:
            self.fonts[key]=ImageFont.truetype(str(windows_font('arialbi.ttf' if italic else 'arialbd.ttf')),size)
        return self.fonts[key]

    def fitted(self, draw: ImageDraw.ImageDraw, value: str, maximum: int, width: int,
               minimum: int = 14, italic: bool = False) -> ImageFont.FreeTypeFont:
        for size in range(maximum,minimum-1,-1):
            font=self.font(size,italic)
            if draw.textlength(value,font=font)<=width:
                return font
        return self.font(minimum,italic)

    def panel(self, canvas: Image.Image, box: tuple, focus: tuple, progress: float,
              direction: int = 1, seconds: float = 0, effect: bool = False) -> None:
        x,y,w,h=box
        fx,fy,zoom=focus
        # Independently animated crop/zoom for each comic panel.
        z=zoom*(1+.065*progress)
        cw=min(self.plate.width,self.plate.height*w/h)/z
        ch=cw*h/w
        cx=fx*self.plate.width+direction*(progress-.5)*self.plate.width*.045
        cy=fy*self.plate.height+(progress-.5)*self.plate.height*.018
        left=max(0,min(self.plate.width-cw,cx-cw/2))
        top=max(0,min(self.plate.height-ch,cy-ch/2))
        tile=self.plate.transform((w,h),Image.Transform.EXTENT,(left,top,left+cw,top+ch),Image.Resampling.BICUBIC).convert('RGBA')
        tile=Image.alpha_composite(tile,self.halftone.crop((0,0,w,h)))
        if effect:
            self.effects(tile,seconds)
        d=ImageDraw.Draw(canvas)
        d.rectangle((x+6,y+7,x+w+6,y+h+7),fill=INK)
        d.rectangle((x-4,y-4,x+w+4,y+h+4),fill=INK)
        canvas.paste(tile.convert('RGB'),(x,y))
        d.rectangle((x+2,y+2,x+w-3,y+h-3),outline=PAPER,width=2)

    def caption_box(self, canvas: Image.Image, xy: tuple, value: str, *, accent: str = GOLD,
                    max_width: int = 620, size: int = 22) -> None:
        d=ImageDraw.Draw(canvas)
        font=self.fitted(d,value,size,max_width-30)
        w=min(max_width,int(d.textlength(value,font=font))+30)
        x,y=xy
        d.rectangle((x+4,y+4,x+w+4,y+40),fill=INK)
        d.rectangle((x,y,x+w,y+36),fill=accent,outline=INK,width=3)
        d.text((x+15,y+6),value,fill=INK,font=font)

    def effects(self, tile: Image.Image, seconds: float) -> None:
        """Subtle independently moving atmospheric/ink effects within a panel."""
        d=ImageDraw.Draw(tile,'RGBA')
        w,h=tile.size
        if self.kind=='landscape':
            # Drifting clouds and a small flock add movement outside the camera.
            for i in range(4):
                x=(w*.32+i*37+seconds*17)%(w+80)-40
                y=h*.16+math.sin(seconds*.9+i)*9
                d.line([(x-8,y-3),(x,y),(x+8,y-4)],fill=(30,38,38,190),width=2)
            for i in range(8):
                x=(i*173+seconds*10)%(w+70)-35
                y=(i*61)%(max(1,h-40))+20
                d.ellipse((x,y,x+3,y+3),fill=(255,233,170,95))
        elif self.kind=='locations':
            for i in range(11):
                x=(i*109+seconds*8)%w
                y=h*.38+(i*31)%(max(1,int(h*.5)))
                d.ellipse((x,y,x+2,y+2),fill=(255,228,154,110))
        elif self.kind=='connections':
            # Graphic flow streaks indicate exchange without claiming exact routes.
            for i in range(5):
                x=(seconds*65+i*181)%(w+80)-40
                y=h*.80+i*5
                d.line([(x-22,y+5),(x,y)],fill=(248,216,149,100),width=2)
        else:
            # Intermittent comic accent marks near the metalwork focal area.
            pulse=(seconds*1.7)%1
            if pulse<.24:
                cx,cy=w*.57,h*.62
                for i in range(7):
                    a=i*math.tau/7
                    near,far=12+12*pulse,22+30*pulse
                    d.line([(cx+near*math.cos(a),cy+near*math.sin(a)),
                            (cx+far*math.cos(a),cy+far*math.sin(a))],fill=(255,222,131,180),width=2)

    def frame(self, seconds: float) -> Image.Image:
        index=next((i for i,b in enumerate(self.beats) if seconds < b['start']+b['duration']),len(self.beats)-1)
        beat=self.beats[index]
        p=max(0,min(1,(seconds-beat['start'])/beat['duration']))
        eased=p*p*(3-2*p)
        canvas=self.paper.copy()
        if self.kind=='landscape':
            self.landscape(canvas,index,eased,seconds)
        elif self.kind=='locations':
            self.courts(canvas,index,eased,seconds)
        elif self.kind=='connections':
            self.connections(canvas,index,eased,seconds)
        else:
            self.crafts(canvas,index,eased,seconds)
        d=ImageDraw.Draw(canvas)
        # Graphic-novel masthead, with a separate subtitle-only panel below.
        d.polygon([(0,0),(1280,0),(1280,84),(0,94)],fill=INK)
        d.text((27,12),'HISTORYFORGE  /  A DECCAN CHRONICLE',font=self.font(13),fill=GOLD)
        title=self.scene['title'].upper()
        d.text((25,33),title,font=self.fitted(d,title,32,1070,18,True),fill=PAPER)
        d.rectangle((1143,12,1255,65),fill=GOLD)
        d.text((1199,22),f'{self.number:02} / {self.total:02}',font=self.font(26),fill=INK,anchor='mt')
        # No decoration enters y=602..706: reserved for two subtitle lines.
        d.rectangle((0,600,1280,720),fill=INK)
        d.text((27,580),'ILLUSTRATIVE HISTORY  /  MOTION COMIC',font=self.font(11),fill=INK)
        d.text((1252,580),f'PANEL {index+1:02} / {len(self.beats):02}',font=self.font(11),fill=INK,anchor='rt')
        d.rectangle((0,714,int(1280*min(1,seconds/self.duration)),720),fill=GOLD)
        # Quick page-gutter wipe at beat changes; never flashes the caption area.
        elapsed=max(0,seconds-beat['start'])
        if index and elapsed<.20:
            x=int(1280*elapsed/.20)
            d.polygon([(x-100,96),(x-38,96),(x+40,574),(x-24,574)],fill=PAPER,outline=INK,width=4)
        return canvas

    def landscape(self, c: Image.Image, beat: int, p: float, t: float) -> None:
        if beat%3==0:
            self.panel(c,(24,108,920,458),(.53,.49,1.02),p,seconds=t,effect=True)
            self.panel(c,(966,108,290,216),(.79,.42,1.7),p,-1)
            self.panel(c,(966,346,290,220),(.27,.70,1.6),p)
            self.caption_box(c,(42,128),'BEFORE SHIVAJI...',max_width=510,size=29)
            self.caption_box(c,(984,283),'FORTS & HILLS',max_width=255,size=16)
        elif beat%3==1:
            self.panel(c,(24,108,594,458),(.32,.55,1.12),p,seconds=t,effect=True)
            self.panel(c,(642,108,614,458),(.70,.52,1.18),p,-1)
            self.caption_box(c,(43,130),'SOUTH-CENTRAL INDIA',max_width=550,size=24)
            self.caption_box(c,(663,509),'THE DECCAN PLATEAU',max_width=558,size=25)
        else:
            self.panel(c,(24,108,1232,458),(.50,.56,1.03),p,seconds=t,effect=True)
            self.caption_box(c,(44,126),'THE LAND SETS THE STAGE',max_width=760,size=30)
            self.panel(c,(917,351,316,194),(.60,.74,1.8),p,-1)

    def courts(self, c: Image.Image, beat: int, p: float, t: float) -> None:
        if beat%3==1:
            self.panel(c,(24,108,1232,458),(.50,.47,1.01),p,seconds=t,effect=True)
            names=['AHMADNAGAR','BERAR','BIDAR','BIJAPUR','GOLCONDA']
            for i,name in enumerate(names):
                reveal=max(0,min(1,p*4-i*.35))
                if reveal:
                    y=500+int((1-reveal)*55)
                    self.caption_box(c,(42+i*243,y),name,max_width=222,size=20)
        else:
            self.panel(c,(24,108,766,458),(.39,.44,1.03),p,seconds=t,effect=True)
            self.panel(c,(814,108,442,458),(.83,.55,1.08),p,-1)
            self.caption_box(c,(44,129),'FIVE COURTS EMERGE' if beat%3==0 else 'POWER & CULTURE',max_width=660,size=29)
            self.caption_box(c,(834,510),'LIFE AT COURT',max_width=400,size=23)

    def connections(self, c: Image.Image, beat: int, p: float, t: float) -> None:
        if beat%3==0:
            self.panel(c,(24,108,1232,458),(.5,.5,1.01),p,seconds=t,effect=True)
            self.caption_box(c,(44,129),'A WORLD OF CONNECTIONS',max_width=810,size=30)
            self.caption_box(c,(44,510),'IRAN / TURKEY / AFRICA / EUROPE',max_width=840,size=25)
        elif beat%3==1:
            for i,(focus,label) in enumerate([((.22,.57,1.32),'ARTISTS'),((.50,.51,1.3),'POETS'),((.77,.56,1.3),'TRADERS')]):
                self.panel(c,(24+i*419,108,394,458),focus,p,1 if i%2 else -1,seconds=t,effect=i==2)
                self.caption_box(c,(43+i*419,129),label,max_width=350,size=27)
        else:
            self.panel(c,(24,108,804,458),(.48,.54,1.10),p,seconds=t,effect=True)
            self.panel(c,(852,108,404,216),(.25,.62,1.75),p,-1)
            self.panel(c,(852,346,404,220),(.73,.64,1.65),p)
            self.caption_box(c,(44,128),'IDEAS TRAVEL WITH PEOPLE',max_width=740,size=28)

    def crafts(self, c: Image.Image, beat: int, p: float, t: float) -> None:
        if beat%3==0:
            for i,(focus,label) in enumerate([((.17,.58,1.05),'PAINTING'),((.51,.52,1.02),'METALWORK'),((.84,.56,1.03),'STONE CARVING')]):
                self.panel(c,(24+i*419,108,394,458),focus,p,1 if i%2 else -1,seconds=t,effect=i==1)
                self.caption_box(c,(41+i*419,129),label,max_width=354,size=24)
        elif beat%3==1:
            self.panel(c,(24,108,1232,458),(.5,.50,1.01),p,seconds=t,effect=True)
            self.caption_box(c,(44,128),'HISTORY BEYOND BATTLES',max_width=810,size=30)
            self.panel(c,(920,339,310,207),(.21,.67,1.65),p,-1)
        else:
            self.panel(c,(24,108,594,458),(.17,.57,1.18),p,seconds=t)
            self.panel(c,(642,108,614,458),(.79,.29,1.12),p,-1)
            self.caption_box(c,(43,129),'ART',max_width=540,size=32)
            self.caption_box(c,(663,129),'ARCHITECTURE',max_width=550,size=32)
