from pathlib import Path
import pytest
from PIL import Image,ImageChops,ImageDraw
from historyforge.comic import ComicScene,INK
from historyforge.production import produce
from historyforge.research import ValidationError
from historyforge.storage import load

ROOT=Path(__file__).resolve().parents[1]


def fixture(kind):
    image=Image.new('RGB',(1280,720),'#708080')
    d=ImageDraw.Draw(image)
    for x in range(0,1280,80):
        d.rectangle((x,0,x+30,719),fill='#dac482')
    beats=[{'label':'A long scene label','start':i*4,'duration':4} for i in range(3)]
    return ComicScene(image,{'title':'A cinematic comic sample'},{'animation':kind},beats,12,1,4)


@pytest.mark.parametrize('kind',['landscape','locations','connections','crafts'])
def test_comic_shots_move_and_change_with_narration_without_caption_collision(kind):
    renderer=fixture(kind)
    first,moving,next_beat=renderer.frame(.5),renderer.frame(1.7),renderer.frame(5.5)
    region=(25,170,1254,565)
    assert ImageChops.difference(first.crop(region),moving.crop(region)).getbbox()
    assert ImageChops.difference(moving.crop(region),next_beat.crop(region)).getbbox()
    for frame in (first,moving,next_beat,renderer.frame(10)):
        assert frame.size==(1280,720) and frame.mode=='RGB'
        panel=frame.crop((0,604,1280,706))
        assert ImageChops.difference(panel,Image.new('RGB',panel.size,INK)).getbbox() is None


def test_independent_atmosphere_moves_without_camera_change():
    renderer=fixture('landscape')
    a,b=Image.new('RGBA',(500,300),'#607070'),Image.new('RGBA',(500,300),'#607070')
    renderer.effects(a,.2)
    renderer.effects(b,.9)
    assert ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox()


@pytest.mark.parametrize('style',['motion-comic','unknown'])
def test_comic_requires_verified_art_before_creating_output(tmp_path,style):
    with pytest.raises(ValidationError):
        produce(tmp_path,load(ROOT/'examples/deccan-offline-2d-reviewed.json'),'invalid',visual_style=style)
    assert not (tmp_path/'Output').exists()
