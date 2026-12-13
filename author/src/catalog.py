"""Material catalogue shared by Blender and glTF, not a screen colour filter.
sRGB swatches are visual estimates.  Unit is m per repeat, two axes where needed.
"""
import re
from pathlib import Path
from functools import lru_cache
TEX=Path(__file__).resolve().parent.parent/'textures'
SCALES={'stone':(3.6,3.6),'pavers':(3,3),'tile':(3.2,3.2),'panel':(3.6,3.6),
        'render':(2.5,2.5),'plaster':(2.8,2.8),'epdm':(1.74,1.74),'blacktop':(2.8,2.8),
        'grass':(2.4,2.4),'turf':(2.2,2.2),'linen':(.33,.33),'satin':(.9,.9),
        'chalk':(2.9,1.32),'granite':(1.18,1.18),'oak':(2.3,1.28),'maple':(2.64,1.39),
        'bark':(1.68,2.72),'water':(3.25,3.9),'caustic':(2.87,3.28),'mosaic':(1.6,1.6),
        'mesh':(.168,.168),'goal':(.091,.091),'ash':(1,1),'shrub':(1,1),
        'wallBalcony':(12.4,12.4),'wallFlat':(12.4,12.4),'wallSide':(12.4,12.4)}
# Visually neutral daylight, using lighter joinery than the raw flat V5 colours.
CAMPUS=dict(snow='f1f2ee',wall='e4e6e4',concrete='b5b8b8',pave='acb1b1',pale='d3d4d0',stone='c6c9c8',
             grey='92999b',edge='737b7c',glass='304656',glass2='385365',glass3='46677c',lite='6e91a8',
             shell='e6e4da',shellB='e7e4da',lip='d6d5cc',aluminium='c4c5bd',ivory='eaeae3',joint='b2b3ab',
             glassA='3f5866',glassB='425c6a',glassC='3b505f',glassD='4b6575',
             glassE='223945',glassF='243d49',glassG='203844',glassH='233e4b',
             grass='7d9849',grass2='6f914e',grass3='8ca954',pitch1='628e4b',pitch2='82a955',
             track='538fb7',tracklight='72aec7',turq='74b9b0',gymBlue='528ea5',gymSurf='6fac9e',
             line='f2f2ec',tennis='518e7a',blue='289bd1',yellow='efcb2f',teal='21ac88',seagreen='53b795',
             meshgreen='226360',sportMesh='193f40',goalMesh='e2e5e2',lane='737576',fabric='f0ede4',
             dark='2a3237',steel='4c585e',graphite='43484b',bark='80634b',granite='c9bcb2',gold='c18d3d',
             archGlass='2e4b60',archPane='355970',archClad='e7e8e5',archPaving='9da3a6',
             archGreen='19ae83',archBlue='279bdb',archAmber='edc425',archStone='c4c9cb')
INDOOR=dict(snow='f2f2ef',wall='e3e5e3',stone='c8c6be',pale='dad9d2',maple='d9b78d',maple2='d4af83',maple3='c9a57b',
            courtAsh='efd8b2',courtBirch='e9d2ad',courtMilk='f1ddb9',courtWheat='e6cca7',courtSeam='bf9f79',
            padIce='76a0c6',padInk='517698',whiteMark='fafaf7',sky='9ab6c7',oak='cfaa7b',
            gymDaylight='d9e7ee',gymSkyglass='d1e0ea',gymTransom='a8bfce',archblue='a6cbd8',
            pool='55acb6',water='6ab2bb',marine='264767',chalkGreen='225446',chalkB='224f43',
            deskCover='7997c2',deskHem='5e81b0',seatBlue='61a3c6',desk='669fca',yellowDoor='e8be39',
            blind='51769a',blind2='648bb0',hallFrost='bed8dd',hallBlue='6496ad',ceilingFan='c0c7cb')
def linear(s):
    def f(v):
        x=int(v,16)/255.
        return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return [round(f(s[i:i+2]),7) for i in (0,2,4)]
def describe(name,hexvalue,interior=False):
    key=name
    col=(INDOOR if interior else CAMPUS).get(name,INDOOR.get(name,hexvalue))
    tex=None;normal=.38;rough=.64;metal=0.;alpha=1.;cutoff=0.;emission=0.;spec=.34
    def one(names):return key in names.split()
    if one('sc8Letter sc8Gold'):
        emission=.4 if key=='sc8Letter' else .16
    elif one('lo8Polish'):
        tex='stone';rough=.19;normal=.076;spec=.52
    elif one('lo8Dado'):
        tex='plaster';rough=.49;normal=.11
    elif one('lo8Blue'):
        tex='tile';rough=.32;normal=.094
    elif one('lo8Steel'):
        metal=.62;rough=.26
    elif one('lo8Black'):
        metal=.38;rough=.32
    elif one('bhFloor bhBorder'):
        tex='epdm';rough=.459;normal=.084;spec=.37
    elif one('bhWall bhDado bhRice'):
        tex='plaster';rough=.56;normal=.12
    elif one('bhPad'):
        rough=.42;spec=.36
    elif one('bhSteel'):
        metal=.554;rough=.34
    elif one('b8Court b8Key b8Run b8Paint b8Rubber'):
        tex='epdm';rough=.69;normal=.36
    elif one('b8Wall b8Paper'):
        tex='plaster';rough=.57;normal=.23
    elif one('b8Pave'):
        tex='stone';rough=.48;normal=.38
    elif one('b8Glow'):
        emission=3.21;rough=.25
    elif one('b8Wood'):
        tex='oak';rough=.43;normal=.4
    elif one('grass grass2 grass3 green1 green2 green3 green4 green5 soil'):
        tex='grass';rough=.91;normal=.52;spec=.14
    elif key.startswith('leafCard') or key.startswith('bushCard'):
        tex='ash' if key.startswith('leafCard') else 'shrub';rough=.83;cutoff=.38;spec=.14
    elif one('pitch1 pitch2'):
        tex='turf';rough=.875;normal=.76;spec=.17
    elif one('track turq aqua tennis clay gymBlue gymSurf tracklight archAqua playground surfBlue surfGreen gymTrack sidelinePad seagreen'):
        tex='epdm';rough=.754;normal=.54;spec=.2
    elif one('pave archPaving'):
        tex='pavers';rough=.735;normal=.55
    elif one('lane asphalt'):
        tex='blacktop';rough=.86;normal=.57
    elif one('tile hallStone hallBlue stoneGrey venueStone poolDeck'):
        tex='tile';rough=.363;normal=.35
    elif one('stone pale archStone stepStone edgeStone'):
        tex='tile' if interior else 'stone';rough=.34 if interior else .702;normal=.43
    elif one('granite'):
        tex='granite';rough=.505;normal=.47
    elif one('vinyl vinylB'):
        tex='plaster';rough=.34;normal=.13
    elif one('concrete base grey rim soffit archSoffit putty archReveal cement artCast'):
        tex='plaster';rough=.72;normal=.47
    elif one('archClad wall archPanel wingPanel windowPanel') and not interior:
        tex='panel';rough=.58;normal=.34
    elif one('wall snow archblue archWhite chalk fleece skim talc cream ivory shell shellB lip artClad'):
        tex='render';rough=.69 if interior else .62;normal=.39
    elif one('cedar oak walnut wood wood2 standTimber standFascia cork level stemOak stemDark stemLight stemSeat warmOak venueOak'):
        tex='oak';rough=.39 if interior else .53;normal=.6
    elif one('maple maple2 maple3 courtAsh courtMilk courtWheat courtBirch'):
        tex='maple';rough=.305;normal=.31;spec=.39
    elif one('bark'):
        tex='bark';rough=.86;normal=.66
    elif one('chalkGreen chalkB board'):
        tex='chalk';rough=.475;normal=.56
    elif one('fabric blind blind2 curtain padIce padInk deskCover deskHem felt schoolBag schoolBagB'):
        tex='linen';rough=.807;normal=.44;spec=.21
    elif one('water'):
        tex='water';alpha=.37;rough=.135;normal=.53;spec=.49
    elif one('pool'):
        tex='caustic';rough=.42;normal=.34
    elif one('meshPool poolTile poolTileB tiledDeck laneTile poolWall'):
        tex='mosaic';rough=.34
    elif one('glassBoard day classTransom'):
        alpha={'glassBoard':.235,'day':.137,'classTransom':.225}[key];rough=.109;metal=.06;spec=.52
    elif one('gymDaylight gymSkyglass gymTransom venueFrost hallFrost'):
        rough=.28;metal=.065;emission={'hallFrost':.72,'venueFrost':.62,'gymDaylight':1.18,'gymTransom':.66,'gymSkyglass':1.0}[key]
    elif one('skyboxGlass'):
        rough=.18;metal=.21;emission=.4
    elif one('glass glass2 glass3 lite archPane archGlass gymGlass darkGlass classGlass artGlass paneSide cityGlass') or re.fullmatch(r'glass[A-H]',key):
        rough=.158 if not interior else .22;metal=.43 if not interior else .255;spec=.48
        if interior and key=='lite':emission=.47
    elif one('light lamp clockLight classScreen clockRed hallGreen'):
        emission={'light':5.4,'lamp':2.85,'clockLight':1.95,'classScreen':.71,'clockRed':1.11,'hallGreen':.65}[key]
        rough=.27
    elif one('led archLED screenBlack'):
        rough=.37;metal=.08;emission=.125
    elif one('sportMesh goalMesh'):
        tex='mesh' if key=='sportMesh' else 'goal';rough=.67;cutoff=.22
    elif one('cityBalcony cityBalconyCool cityBalconySand cityFlat cityFlatSand cityFlatGrey citySide citySideSand citySideGrey'):
        tex='wallBalcony' if 'Balcony' in key else 'wallFlat' if 'Flat' in key else 'wallSide';rough=.69
    elif one('silver archRail sportRail postSilver steel sportFrame bronze archBronze archSign frame greyMetal schoolMetal venueFrame gold schoolGold edge graphite archFrame meshBlue iron aluminium metal trim darkMetal gymCharcoal gymTrim sidelineDrain postInk cable courtSeam frameGray'):
        metal=.64 if one('steel sportRail archRail silver schoolMetal bronze archBronze postSilver gold schoolGold aluminium') else .40
        rough=.32 if metal>.5 else .435
    elif one('yellowDoor lockerGrey lockerSeam lockerSide binGray sheet ceilingFan fanShade schoolTube deskPipe lockerRecess'):
        tex='satin';metal=.19;rough=.399;normal=.16
    elif one('desk tray seatBlue seat deskBand bakelite poly bottle'):
        tex='satin';rough=.38;normal=.18
    elif one('line whiteMark lanePaint sportGold'):
        rough=.745;spec=.20
    elif one('archBlue archAmber archGreen blue yellow teal artRed artStrip'):
        rough=.46;metal=.078
    if name in ['cityFlat','cityFlatSand','cityFlatGrey','citySide','citySideSand','citySideGrey','cityBalcony','cityBalconyCool','cityBalconySand']:spec=.18
    maps={}
    if tex:
        for ext in ['jpg','png']:
            p=TEX/f'{tex}.{ext}'
            if p.exists():maps['base']=p.name;break
        if (TEX/f'{tex}_n.jpg').exists():maps['normal']=tex+'_n.jpg'
    return dict(name=key,hex=col,color=linear(col),rough=rough,metal=metal,alpha=alpha,cutoff=cutoff,emission=emission,spec=spec,
                tex=tex,scale=SCALES.get(tex,(1.,1.)),normal=normal if 'normal' in maps else 0,maps=maps)
