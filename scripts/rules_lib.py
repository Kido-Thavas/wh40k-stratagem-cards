import re, html, numpy as np, pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFont, ImageOps
X0,Y0,CW,CH=27.6,44.16,180.0,252.0
FA="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
FS="/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FSB="/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FM="/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"
FONT_FALLBACKS = {
    FA: [FSB, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"],
    FS: ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"],
    FSB: ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"],
    FM: ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "C:/Windows/Fonts/consola.ttf", "/System/Library/Fonts/Supplemental/Courier New.ttf"],
}
def font(path,size):
    for candidate in (path, *FONT_FALLBACKS.get(path, [])):
        try:
            return ImageFont.truetype(candidate,size)
        except OSError:
            continue
    raise OSError(f"could not load font {path!r} or any configured fallback")
PALE=(214,232,200)
KINDS={"army":dict(color=(6,118,100),label="ARMY RULE"),
       "detachment":dict(color=(86,52,128),label="DETACHMENT RULE"),
       "enhancement":dict(color=(160,112,12),label="ENHANCEMENT")}
BOLD_TERMS=["Starting Strength","Below Half-strength","Battle-shocked","Miracle dice"]
SCALES=(1.3,1.2,1.1,1.0,.93,.87,.82)
_TERM=re.compile(r"\[[A-Z][^\]\n]{0,40}\]|"+"|".join(re.escape(x) for x in BOLD_TERMS),re.I)

def is_head(block):
    return block.startswith("**") and block.endswith("**") and block.count("**")==2

def is_open(block):
    return is_head(block) or block.rstrip().endswith(":")

def head_pad(block,index,height):
    return int(.010*height) if index>0 and is_head(block) else 0

def gap(height):
    return int(.016*height)

def bold_terms(line):
    parts=re.split(r"(\*\*)",line);out=[];bold=False
    for part in parts:
        if part=="**": bold=not bold;out.append(part)
        else: out.append(part if bold else _TERM.sub(lambda match:"**"+match.group(0)+"**",part))
    return "".join(out)

def template(pdf,pg,cell,H):
    page=pdfium.PdfDocument(pdf)[pg-1];pw,ph=page.get_size();r,c=divmod(cell,3)
    l,t=X0+c*CW+0.6,Y0+r*CH+0.6;rr,b=X0+(c+1)*CW-0.6,Y0+(r+1)*CH-1.45
    return page.render(scale=H/CH,crop=(l,ph-b,pw-rr,t)).to_pil().convert("RGB").resize((round(H*CW/CH),H),Image.LANCZOS)
def html_to_blocks(s,keep_examples=False):
    s=s or ""
    if not keep_examples: s=re.sub(r'<div class="redExample">.*?</div>',"",s,flags=re.S)
    def table(m):
        rows=[]
        for tr in re.findall(r"<tr.*?>(.*?)</tr>",m.group(0),flags=re.S):
            cells=[re.sub(r"<[^>]+>","",c).strip() for c in re.findall(r"<t[dh].*?>(.*?)</t[dh]>",tr,flags=re.S)]
            cells=[c for c in cells if c]
            if not cells: continue
            rows.append(("• **"+cells[0]+":** "+" – ".join(cells[1:])) if len(cells)>1 else "• "+cells[0])
        if rows and rows[0].isupper() or (rows and rows[0].replace("**","").replace("• ","").upper()==rows[0].replace("**","").replace("• ","")): rows=rows[1:]
        return "\n"+"\n".join(rows)+"\n"
    s=re.sub(r"<table.*?</table>",table,s,flags=re.S)
    s=re.sub(r'<div class="[^"]*str11Name[^"]*">(.*?)</div>',lambda m:"<br>**"+m.group(1).strip()+"**<br>",s,flags=re.S)
    s=re.sub(r"\$[A-Z]+\$","",s)
    s=re.sub(r'<span class="hi_custom">(.*?)</span>',lambda m:"<br>**"+m.group(1).strip()+"**<br>",s,flags=re.S)
    s=re.sub(r'<span class="kwb[^"]*">(.*?)</span>',lambda m:"**"+m.group(1).strip().upper()+"**",s,flags=re.S)
    s=re.sub(r"</?(b|strong)>","**",s)
    s=re.sub(r"<li[^>]*>","\n• ",s);s=re.sub(r"<br\s*/?>","\n",s);s=re.sub(r"<h[1-6][^>]*>","\n",s);s=re.sub(r"</(ul|ol|div|p|tr|h[1-6])>","\n",s)
    s=re.sub(r"<[^>]+>","",s);s=html.unescape(s);s=re.sub(r"\*\*[ \t\xa0]*\*\*"," ",s);s=re.sub(r"[ \t\xa0]+([.,;:])",r"\1",s)
    out=[]
    for ln in s.split("\n"):
        ln=re.sub(r"[ \t\xa0]+"," ",ln).strip()
        if ln: out.append(bold_terms(ln))
    return out
def runs(s):
    out=[];bold=False
    for part in re.split(r"(\*\*)",s):
        if part=="**": bold=not bold
        elif part: out.append((part,bold))
    return out
def wrap(d,s,fr,fb,maxw):
    words=[(w,b) for t,b in runs(s) for w in re.findall(r"\S+|\s+",t)]
    lines=[[]];x=0
    for w,b in words:
        wl=d.textlength(w,font=fb if b else fr)
        if w.isspace():
            if lines[-1]: lines[-1].append((w,b));x+=wl
            continue
        if x+wl>maxw and lines[-1]: lines.append([]);x=0
        lines[-1].append((w,b));x+=wl
    return lines
def lerp_img(im,xa,xb,y0,y1,x0,x1):
    def col(x):
        c=np.asarray(im.crop((x-6,y0,x+7,y1))).astype(float).mean(axis=1)
        k=61;pad=np.pad(c,((k//2,k//2),(0,0)),mode="edge");ker=np.ones(k)/k
        return np.stack([np.convolve(pad[:,i],ker,mode="valid") for i in range(3)],axis=1)[:,None,:]
    a=col(xa);b=col(xb)
    t=np.linspace(0,1,x1-x0)[None,:,None]
    return Image.fromarray((a*(1-t)+b*t).astype("uint8"),"RGB")
def emblem(d,kind,cx,cy,W,u):
    r=int(.052*W)
    if kind=="detachment":   # shield
        pts=[(cx-r,cy-r*.9),(cx+r,cy-r*.9),(cx+r,cy+r*.15),(cx,cy+r*1.1),(cx-r,cy+r*.15)]
        d.polygon(pts,outline=PALE,width=int(4*u))
        s=.58;d.polygon([(cx-r*s,cy-r*s*.9),(cx+r*s,cy-r*s*.9),(cx+r*s,cy+r*s*.1),(cx,cy+r*s*1.0),(cx-r*s,cy+r*s*.1)],outline=PALE,width=int(3*u))
        d.ellipse([cx-7*u,cy-9*u,cx+7*u,cy+5*u],fill=PALE)
    elif kind=="enhancement":   # hexagon + star
        import math
        hx=[(cx+r*math.cos(math.radians(60*i+30)),cy+r*math.sin(math.radians(60*i+30))) for i in range(6)]
        d.polygon(hx,outline=PALE,width=int(4*u))
        for k,a in enumerate(range(0,360,90)):
            rr=math.radians(a);d.line([(cx,cy),(cx+math.cos(rr)*r*.55,cy+math.sin(rr)*r*.55)],fill=PALE,width=int(4*u))
        d.ellipse([cx-9*u,cy-9*u,cx+9*u,cy+9*u],fill=PALE)
    else:
        for r_,wd in [(r,int(4*u)),(int(r*.62),int(3*u))]:
            d.polygon([(cx,cy-r_),(cx+r_,cy),(cx,cy+r_),(cx-r_,cy)],outline=PALE,width=wd)
        d.ellipse([cx-8*u,cy-8*u,cx+8*u,cy+8*u],fill=PALE)
def fonts(H,scale):
    return (font(FS,int(.0198*H*scale)),font(FSB,int(.0198*H*scale)),int(.0262*H*scale),font(FM,int(.0172*H)))
def text_end(d,blocks,flavor,H,W,scale,has_flavor):
    L,R=int(.062*W),int(.80*W);fr,fb,lh,fm=fonts(H,scale);y=int(.195*H)
    if has_flavor and flavor:
        y+=len(wrap(d,flavor,fm,fm,R-L))*int(.0225*H)+int(.008*H)+int(.022*H)
    else: y+=int(.004*H)
    for j,blk in enumerate(blocks):
        bullet=blk.startswith("• ");ind=int(.03*W) if bullet else 0
        y+=head_pad(blk,j,H)+len(wrap(d,blk[2:] if bullet else blk,fr,fb,R-L-ind))*lh+gap(H)
    return y
def draw_card(tpl,kind,title,sub,legend,blocks,out,box=("",""),footer=None,chips=(),H=2048,scale=1.0,part=None):
    im=tpl.copy();W=im.size[0];d=ImageDraw.Draw(im);u=H/1000;L,R=int(.062*W),int(.80*W);acc=KINDS[kind]["color"]
    y0,y1=int(.1745*H),int(.984*H);xs0,xs1=int(.008*W),int(.832*W)
    im.paste(lerp_img(im,int(.03*W),int(.822*W),y0,y1,xs0,xs1),(xs0,y0))
    sx0,sx1=int(.836*W),int(.994*W)
    im.paste(ImageOps.flip(im.crop((sx0,int(.545*H),sx1,int(.975*H)))),(sx0,int(.1135*H)))
    emblem(d,kind,(sx0+sx1)//2,int(.255*H),W,u)
    d.rectangle([int(.006*W),0,int(.83*W),int(.1135*H)],fill=(5,5,5))
    hc=[im.getpixel((int(.9*W),int(.012*H))),im.getpixel((int(.9*W),int(.106*H)))];bx0,bx1=int(.842*W),int(.992*W)
    for yy in range(int(.02*H),int(.105*H)):
        t=(yy-.02*H)/(.085*H);d.line([(bx0,yy),(bx1,yy)],fill=tuple(int(hc[0][i]+(hc[1][i]-hc[0][i])*t) for i in range(3)))
    big,small=box;cxb=(bx0+bx1)/2
    if small:
        d.text((cxb,.049*H),big,font=font(FA,int(.046*H)),fill=(10,10,10),anchor="mm")
        d.text((cxb,.087*H),small,font=font(FA,int(.0165*H)),fill=(40,40,40),anchor="mm")
    else: d.text((cxb,.0625*H),big,font=font(FA,int(.026*H)),fill=(10,10,10),anchor="mm")
    sz=int(.034*H);ft=font(FA,sz);tt=title+(f"  ({part})" if part else "")
    while d.textlength(tt,font=ft)>R-L: sz-=2;ft=font(FA,sz)
    d.text((L,.057*H),tt,font=ft,fill=PALE,anchor="lm")
    d.rectangle([int(.006*W),int(.1135*H),int(.832*W),int(.1735*H)],fill=acc)
    bs=int(.0145*H);fb_=font(FA,bs);tr=3*u
    while sum(d.textlength(c,font=fb_)+tr for c in sub.upper())>R-L: bs-=1;fb_=font(FA,bs)
    x=L
    for ch in sub.upper(): d.text((x,.1435*H),ch,font=fb_,fill=(250,250,245),anchor="lm");x+=d.textlength(ch,font=fb_)+tr
    fr,fbd,lh,fm=fonts(H,scale);y=int(.195*H)
    if legend and part in (None,"1/2"):
        for ln in wrap(d,legend,fm,fm,R-L): d.text((L,y),"".join(w for w,_ in ln).strip(),font=fm,fill=(95,95,95));y+=int(.0225*H)
        y+=int(.008*H);d.line([(L,y),(R,y)],fill=(15,15,15),width=int(2.5*u));y+=int(.022*H)
    else: y+=int(.004*H)
    for j,blk in enumerate(blocks):
        bullet=blk.startswith("• ");s=blk[2:] if bullet else blk;ind=int(.03*W) if bullet else 0;y+=head_pad(blk,j,H)
        for i,ln in enumerate(wrap(d,s,fr,fbd,R-L-ind)):
            x=L+ind
            if bullet and i==0: d.text((L+int(.006*W),y),"▪",font=fr,fill=(30,30,30))
            for w,b in ln: f_=fbd if b else fr;d.text((x,y),w,font=f_,fill=(28,28,28));x+=d.textlength(w,font=f_)
            y+=lh
        y+=gap(H)
    if footer is not None:   # footer band: faction left, chips right
        fy0,fy1=int(.947*H),int(.984*H);d.rectangle([int(.008*W),fy0,int(.832*W),fy1],fill=(14,14,12));d.rectangle([int(.008*W),fy0-int(.003*H),int(.832*W),fy0],fill=acc)
        ff=font(FSB,int(.0138*H));d.text((L,(fy0+fy1)/2),footer.upper(),font=ff,fill=PALE,anchor="lm")
        if chips:
            txt="  •  ".join(chips).upper();d.text((int(.815*W),(fy0+fy1)/2),txt,font=ff,fill=(200,200,190),anchor="rm")
    im.save(out);return im
def build(tpl,kind,title,sub,legend,html_desc,out,box,footer=None,chips=(),extra=(),H=2048,stem=None):
    W=tpl.size[0];dm=ImageDraw.Draw(Image.new("RGB",(10,10)));blocks=html_to_blocks(html_desc)+list(extra)
    limit=int((.935 if footer is not None else .975)*H)
    for sc in SCALES:
        if text_end(dm,blocks,legend,H,W,sc,True)<=limit: return [out],[draw_card(tpl,kind,title,sub,legend,blocks,out,box,footer,chips,H,sc)]
    def pages_for(scale):
        pages,cur=[],[]
        for block in blocks:
            if cur and text_end(dm,cur+[block],legend if not pages else "",H,W,scale,not pages)>limit:
                cut=len(cur)
                while cut>1 and is_open(cur[cut-1]):
                    cut-=1
                titles=[i for i in range(1,cut) if is_head(cur[i]) and i+1<len(cur) and is_head(cur[i+1])]
                if titles and cut==len(cur):
                    cut=titles[-1]
                pages.append(cur[:cut]);cur=cur[cut:]
            cur.append(block)
        pages.append(cur)
        return pages
    best=None
    for scale in SCALES:
        pages=pages_for(scale)
        if best is None or len(pages)<len(best[1]):
            best=(scale,pages)
        if len(pages)<=len(best[1]) and scale<=1.0:
            break
    scale,pages=best;outputs=[];total=len(pages)
    for number,page_blocks in enumerate(pages,1):
        output=str(out).replace(".png",f"_{number}.png")
        draw_card(tpl,kind,title,sub,legend,page_blocks,output,box,footer,chips,H,scale,f"{number}/{total}")
        outputs.append(output)
    return outputs,[]
