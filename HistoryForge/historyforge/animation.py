"""Narration-timed 2D illustration, diagram and callout animation."""
from .runtime import windows_font
import math
from pathlib import Path
from .research import ValidationError, text
from .storage import guarded, load, sha

FPS = 24
SIZE = (1280, 720)


def validate_visuals(root, manifest, script):
    from PIL import Image
    if set(manifest) != {'version','research_digest','attribution','scenes'} or manifest['version'] != 1:
        raise ValidationError('Invalid visual manifest.')
    if manifest['research_digest'] != script['research_digest']:
        raise ValidationError('Visual manifest does not match the reviewed research.')
    text(manifest['attribution'],'Visual attribution',1000)
    expected = {s['id'] for s in script['scenes']}
    seen = set()
    if not isinstance(manifest['scenes'],list):
        raise ValidationError('Visual scenes must be a list.')
    for scene in manifest['scenes']:
        if not isinstance(scene,dict) or set(scene) != {'id','image','sha256','animation'}:
            raise ValidationError('Each visual needs an ID, image, checksum and animation.')
        if scene['id'] not in expected or scene['id'] in seen:
            raise ValidationError('Duplicate or unknown visual scene.')
        seen.add(scene['id'])
        if scene['animation'] not in {'landscape','locations','connections','crafts'}:
            raise ValidationError('Unknown 2D animation type.')
        text(scene['image'],'Image path',240)
        if Path(scene['image']).is_absolute():
            raise ValidationError('Visual image paths must be relative to the project root.')
        path = guarded(root,scene['image'])
        if sha(path) != scene['sha256']:
            raise ValidationError('Reference illustration checksum mismatch.')
        with Image.open(path) as image:
            if image.width < 1280 or image.height < 720 or image.width*image.height > 20_000_000:
                raise ValidationError('Reference illustrations must be at least 1280 by 720 and at most 20 megapixels.')
            image.verify()
    if seen != expected:
        raise ValidationError('Every scene requires a reference illustration.')
    return manifest


def ease(value):
    value = max(0.0,min(1.0,value))
    return value*value*(3-2*value)


class AnimatedScene:
    """Full-frame artwork with independently moving educational diagram layers."""
    def __init__(self, image, scene, visual, beats, duration, number):
        from PIL import Image, ImageFont, ImageOps
        self.background = ImageOps.fit(image.convert('RGB'),(1408,792),method=Image.Resampling.LANCZOS)
        self.scene, self.visual, self.beats = scene, visual, beats
        self.duration, self.number = duration, number
        self.fonts = {s:ImageFont.truetype(str(windows_font()),s) for s in (16,18,20,22,26,34)}

    def frame(self, seconds):
        from PIL import Image, ImageDraw
        p = min(1,seconds/self.duration)
        # A moving crop supplies camera motion without modifying the source asset.
        x,y = int(25+80*p),int(16+35*(1-p))
        image = self.background.crop((x,y,x+1280,y+720)).convert('RGBA')
        overlay = Image.new('RGBA',SIZE)
        d = ImageDraw.Draw(overlay)
        d.rectangle((0,0,1280,108),fill=(8,20,27,205))
        d.text((36,16),'HISTORYFORGE  /  THE DECCAN',font=self.fonts[16],fill='#e7c487')
        d.text((36,44),self.scene['title'],font=self.fonts[34],fill='white')
        d.text((1000,20),'AI ILLUSTRATION',font=self.fonts[16],fill='#f7e4c4')
        d.rectangle((0,604,1280,720),fill=(7,18,24,224))
        d.rectangle((0,714,int(1280*p),720),fill='#e9b566')
        active = max((i for i,b in enumerate(self.beats) if seconds>=b['start']),default=0)
        beat = self.beats[active]
        local = seconds-beat['start']
        appear = ease(local/0.45)
        label = beat['label']
        width = min(1190,int(d.textlength(label,font=self.fonts[26]))+42)
        y_label = int(542+24*(1-appear))
        d.rounded_rectangle((36,y_label,36+width,y_label+47),radius=8,fill=(8,28,34,225))
        d.text((56,y_label+7),label,font=self.fonts[26],fill='#ffe0a2')
        kind = self.visual['animation']
        if kind == 'landscape':
            # Schematic location inset: deliberately no political borders.
            d.rounded_rectangle((995,132,1244,463),radius=12,fill=(12,32,39,220))
            outline = [(1027,174),(1078,165),(1110,192),(1176,183),(1198,209),(1161,246),
                       (1173,283),(1140,325),(1117,391),(1093,417),(1073,370),(1060,329),
                       (1043,274),(1017,226)]
            d.polygon(outline,fill='#b1a078',outline='#ecd19a')
            radius = 25+9*math.sin(seconds*2.5)
            d.ellipse((1098-radius,314-radius,1098+radius,314+radius),outline='#ffc86d',width=4)
            d.ellipse((1092,308,1104,320),fill='#ffe9b4')
            d.text((1015,435),'DECCAN / schematic',font=self.fonts[16],fill='white')
        elif kind == 'locations':
            # An animated relationship diagram, not a territorial map.
            names = ['Ahmadnagar','Berar','Bidar','Bijapur','Golconda']
            d.rounded_rectangle((760,139,1240,493),radius=12,fill=(8,25,34,205))
            d.text((784,157),'FIVE SUCCESSOR COURTS',font=self.fonts[20],fill='#ffdc94')
            for i,name in enumerate(names):
                start = self.beats[min(1,len(self.beats)-1)]['start']+i*0.35
                reveal = ease((seconds-start)/0.45)
                if reveal<=0: continue
                yy = 217+i*51
                d.line((786,207,786,yy),fill='#cfaa72',width=2)
                d.ellipse((779,yy-7,793,yy+7),fill='#ffd18a')
                d.line((793,yy,812+int(18*reveal),yy),fill='#ffd18a',width=2)
                d.text((842-int(12*reveal),yy-13),name,font=self.fonts[26],fill='white')
        elif kind == 'connections':
            d.rounded_rectangle((754,137,1246,492),radius=12,fill=(8,25,34,218))
            d.text((778,153),'CULTURAL CONNECTIONS',font=self.fonts[20],fill='#ffdc94')
            centre = (1002,337)
            for i,(name,point) in enumerate([('Iran',(839,226)),('Turkey',(1165,226)),
                                            ('Africa',(839,419)),('Europe',(1165,419))]):
                progress = ease((seconds-i*0.3)/1.7)
                end = tuple(int(a+(b-a)*progress) for a,b in zip(point,centre))
                d.line([point,end],fill='#deb276',width=3)
                travel = (seconds*0.35+i*0.23)%1
                pos = tuple(int(a+(b-a)*travel) for a,b in zip(point,centre))
                d.ellipse((pos[0]-5,pos[1]-5,pos[0]+5,pos[1]+5),fill='#ffe6a8')
                d.text((point[0]-32,point[1]-28),name,font=self.fonts[22],fill='white')
            d.ellipse((952,312,1052,361),fill='#ddb472')
            d.text((962,321),'Deccan',font=self.fonts[20],fill='#122b35')
            d.text((781,462),'Connections shown schematically',font=self.fonts[16],fill='#c8d5d8')
        elif kind == 'crafts':
            # Moving focus circles and glints guide the eye to the three crafts.
            focus = int((seconds/2.4)%3)
            for i,(xx,name) in enumerate([(220,'PAINTING'),(638,'METALWORK'),(1040,'STONE CARVING')]):
                yy = 481
                d.rounded_rectangle((xx-104,yy,xx+104,yy+36),radius=8,fill=(7,24,29,215))
                d.text((xx-d.textlength(name,font=self.fonts[18])/2,yy+8),name,font=self.fonts[18],fill='#ffe1a1')
                if i==focus:
                    radius = 50+6*math.sin(seconds*3)
                    d.ellipse((xx-radius,365-radius,xx+radius,365+radius),outline='#ffe1a1',width=3)
                    glint = int(12+7*math.sin(seconds*5))
                    d.line((xx-10,280,xx+10,280),fill='#fff0c9',width=2)
                    d.line((xx,280-glint,xx,280+glint),fill='#fff0c9',width=2)
        return Image.alpha_composite(image,overlay).convert('RGB')
