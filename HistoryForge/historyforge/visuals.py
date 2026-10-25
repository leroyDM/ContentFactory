"""Original editorial graphics. No generated picture is presented as historical evidence."""
from .runtime import windows_font
import math
from pathlib import Path


def card(path, title, series, number, total, *, sources=None):
    from PIL import Image, ImageDraw, ImageFont
    image = Image.new('RGB',(1280,720),'#101c2a')
    draw = ImageDraw.Draw(image)
    fonts = windows_font().parent
    def font(size):
        return ImageFont.truetype(str(fonts/'arial.ttf'),size)
    def wrap(value, face, width):
        lines, line = [], ''
        for word in value.split():
            candidate = (line+' '+word).strip()
            if draw.textlength(candidate,font=face) > width and line:
                lines.append(line)
                line = word
            else:
                line = candidate
        return lines+[line]
    gold = '#dfb66e'
    draw.rectangle((0,0,14,720),fill=gold)
    draw.line((70,100,1210,100),fill='#3e5061',width=2)
    draw.text((70,48),'HISTORYFORGE',font=font(23),fill=gold)
    draw.text((790,50),series.upper()[:30],font=font(20),fill='#b8c7d5')
    if sources:
        draw.text((70,140),'SOURCES & PRODUCTION',font=font(38),fill=gold)
        y = 220
        for source in sources[:3]:
            for line in wrap(source['title'][:150],font(25),1120)[:2]:
                draw.text((70,y),line,font=font(25),fill='#eef1ee')
                y += 34
            y += 15
        if len(sources)>3:
            draw.text((70,465),'Additional references appear in the accompanying source manifest.',font=font(21),fill='#b8c7d5')
        draw.text((70,510),'Narration: Kokoro  |  HistoryForge visuals',font=font(23),fill='#b8c7d5')
        draw.text((70,550),'Full references and review notes accompany this film.',font=font(23),fill='#b8c7d5')
    else:
        draw.text((70,145),f'{number:02} / {total:02}   •   CHAPTER',font=font(23),fill=gold)
        lines = wrap(title,font(53),730)
        if len(lines) > 4:
            raise ValueError('Scene title does not fit the visual card.')
        y = 215
        for line in lines:
            draw.text((70,y),line,font=font(53),fill='#eef1ee')
            y += 67
        draw.line((72,y+24,320,y+24),fill=gold,width=4)
        # Abstract architectural geometry, deliberately not a map or reconstructed monument.
        cx, cy = 1030, 325
        for radius in (170,140,110):
            draw.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline='#31485c',width=2)
        for i in range(12):
            angle = math.tau*i/12
            x,y2 = cx+150*math.cos(angle),cy+150*math.sin(angle)
            draw.ellipse((x-4,y2-4,x+4,y2+4),fill=gold)
        draw.rounded_rectangle((955,252,1105,432),radius=72,outline=gold,width=3)
        draw.line((955,432,1105,432),fill=gold,width=3)
        draw.text((70,520),'HINDI NARRATION  /  ENGLISH SUBTITLES',font=font(18),fill='#92a7ba')
    draw.rectangle((70,586,1210,690),fill='#0a111b')
    image.save(path)
