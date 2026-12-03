#!/usr/bin/env python3
from pathlib import Path
import zipfile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import arabic_reshaper
from bidi.algorithm import get_display

OUT = Path('/home/ubuntu/lulu-store/private_downloads')
OUT.mkdir(parents=True, exist_ok=True)
W, H = A4
M = 42
FONT = 'Helvetica'
font_path = Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
if font_path.exists():
    pdfmetrics.registerFont(TTFont('DejaVu', str(font_path)))
    FONT = 'DejaVu'
NAVY = colors.HexColor('#183B56')
TEAL = colors.HexColor('#159A9C')
CORAL = colors.HexColor('#F26B5E')
GOLD = colors.HexColor('#F4B942')
SKY = colors.HexColor('#EAF5FA')
MINT = colors.HexColor('#E9F6EF')
INK = colors.HexColor('#263746')


def ar(text):
    return get_display(arabic_reshaper.reshape(str(text)))


def text(c, value, x, y, size=11, color=INK, center=False):
    c.setFillColor(color)
    c.setFont(FONT, size)
    (c.drawCentredString if center else c.drawString)(x, y, ar(value))


def header(c, title, subtitle='', page=1, total=5, cover=False):
    c.setFillColor(SKY if cover else colors.white)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setStrokeColor(TEAL)
    c.setLineWidth(2)
    c.roundRect(M-15, M-15, W-2*M+30, H-2*M+30, 12, fill=0, stroke=1)
    c.setFillColor(NAVY)
    c.setFont(FONT, 9)
    c.drawString(M, H-M+3, ar('محمد أحمد · سلسلة لولو الذكية المنقحة'))
    c.setFillColor(NAVY)
    c.setFont(FONT, 22 if cover else 18)
    c.drawCentredString(W/2, H*.70, ar(title))
    if subtitle:
        text(c, subtitle, W/2, H*.70-35, 10, color=INK, center=True)
    c.setStrokeColor(colors.HexColor('#D6E1E5'))
    c.line(M, 30, W-M, 30)
    text(c, f'محمد أحمد · الصفحة {page} من {total}', M, 17, 8, color=colors.HexColor('#61727B'))
    if cover:
        c.setFillColor(GOLD)
        c.circle(W/2, H*.40, 62, fill=1, stroke=0)
        text(c, 'لولو', W/2, H*.38, 24, color=NAVY, center=True)
        text(c, 'اطبع، العب، وتعلم خطوة جديدة كل يوم', W/2, H*.23, 11, color=CORAL, center=True)


def name_box(c):
    c.setFillColor(MINT)
    c.roundRect(M, H-155, W-2*M, 48, 8, fill=1, stroke=0)
    text(c, 'اسم الطفل: __________________________    التاريخ: _______________', M+14, H-135, 11)


def boxes(c, labels, top=H-205, cols=2):
    gap = 16
    box_w = (W-2*M-gap*(cols-1))/cols
    box_h = 92
    for i, label in enumerate(labels):
        row, col = divmod(i, cols)
        x = M + col*(box_w+gap)
        y = top-row*(box_h+gap)-box_h
        c.setFillColor(SKY if i%2 == 0 else MINT)
        c.setStrokeColor(TEAL)
        c.roundRect(x, y, box_w, box_h, 10, fill=1, stroke=1)
        text(c, label, x+box_w/2, y+box_h/2-5, 14, color=NAVY, center=True)
        c.setStrokeColor(GOLD)
        c.circle(x+box_w/2, y+20, 8, fill=0, stroke=1)


def write_book(filename, title, subtitle, pages):
    path = OUT/filename
    c = canvas.Canvas(str(path), pagesize=A4)
    total = len(pages)+1
    header(c, title, subtitle, 1, total, cover=True)
    c.showPage()
    for index, spec in enumerate(pages, start=2):
        header(c, spec['title'], spec.get('subtitle',''), index, total)
        name_box(c)
        if spec['type'] == 'boxes':
            boxes(c, spec['items'])
        elif spec['type'] == 'lines':
            for i, prompt in enumerate(spec['items']):
                y = H-210-i*58
                c.setFillColor(SKY if i%2==0 else colors.white)
                c.roundRect(M, y-25, W-2*M, 42, 8, fill=1, stroke=0)
                text(c, prompt, M+15, y-2, 11, color=NAVY)
                c.setStrokeColor(TEAL)
                c.line(M+180, y, W-M-15, y)
        elif spec['type'] == 'stars':
            for i in range(12):
                x=M+52+(i%4)*125; y=H-230-(i//4)*75
                c.setFillColor(GOLD if i%2==0 else CORAL)
                c.circle(x, y, 20, fill=1, stroke=0)
                text(c, str(i+1), x, y-5, 9, color=colors.white, center=True)
            text(c, 'هدفي الصغير هذا الأسبوع: ___________________________', W/2, 210, 13, color=TEAL, center=True)
        elif spec['type'] == 'draw':
            c.setStrokeColor(CORAL)
            c.setDash(5, 4)
            c.roundRect(M+25, 170, W-2*M-50, 250, 12, fill=0, stroke=1)
            c.setDash()
            text(c, 'ارسم فكرتك هنا ثم اكتب جملة قصيرة عنها:', W/2, 145, 12, color=CORAL, center=True)
            c.line(M+65, 115, W-M-65, 115)
        c.showPage()
    c.save()
    return path


def main():
    books = [
        write_book('lulu-smart-numbers-ar.pdf', 'أكتشف الأرقام مع لولو', 'عدّ، طابق، واكتشف الأنماط', [
            {'title':'أعدّ الأشياء من حولي','subtitle':'ضع دائرة حول العدد الصحيح','type':'boxes','items':['🍎 ١  ٢  ٣','⭐ ٢  ٣  ٤','🐟 ٣  ٤  ٥','🌼 ٤  ٥  ٦']},
            {'title':'ما العدد التالي؟','type':'lines','items':['١، ٢، ٣، ____','٢، ٤، ٦، ____','٥، ٦، ٧، ____','١٠، ٩، ٨، ____']},
            {'title':'أكمل النمط','type':'boxes','items':['🔵 🔴 🔵 ____','⭐ 🌼 ⭐ ____','١ ٢ ١ ٢ ____','▲ ■ ▲ ____']},
            {'title':'نجوم العدّ','subtitle':'اجمع ١٢ نجمة وأخبر عائلتك بما تعلمت','type':'stars'},
        ]),
        write_book('lulu-smart-letters-words-ar.pdf', 'حروف وكلمات مع لولو', 'اسمع الصوت، ابحث عن الحرف، واكتب كلمة', [
            {'title':'حرف اليوم','subtitle':'اختر الحرف الذي تبدأ به الكلمة','type':'boxes','items':['أ — أسد','ب — بطة','ت — تفاحة','م — موز']},
            {'title':'أوصل الحرف بالصورة','type':'lines','items':['أ  ←  أسد / بطة','ب  ←  بيت / تفاحة','ت  ←  تمر / قمر','م  ←  موز / كتاب']},
            {'title':'أكمل الكلمة','type':'lines','items':['__ سد','__ اب','__ مر','__ وز']},
            {'title':'ارسم كلمة تحبها','type':'draw'},
        ]),
        write_book('lulu-smart-feelings-ar.pdf', 'مشاعري الجميلة مع لولو', 'أسمّي شعوري وأطلب المساعدة بأمان', [
            {'title':'كيف أشعر اليوم؟','subtitle':'اختر شعورًا وتحدث عنه مع شخص تثق به','type':'boxes','items':['😊 سعيد','😟 قلق','😡 غاضب','😴 متعب']},
            {'title':'ماذا أستطيع أن أفعل؟','type':'lines','items':['عندما أقلق أستطيع أن أتنفس ببطء.','عندما أغضب أستطيع أن أطلب استراحة.','عندما أحتاج مساعدة أستطيع أن أخبر كبيرًا.','كلمتي اللطيفة لنفسي هي: __________']},
            {'title':'وجوه المشاعر','type':'draw'},
            {'title':'نجمة الهدوء','subtitle':'سجّل كل مرة عبّرت فيها عن شعورك بلطف','type':'stars'},
        ]),
        write_book('lulu-smart-nature-ar.pdf', 'أصدقاء الطبيعة مع لولو', 'نلاحظ، نحمي، ونعتني بالعالم من حولنا', [
            {'title':'من يعيش أين؟','type':'boxes','items':['🐟 الماء','🐦 العش','🐰 الحديقة','🌳 التربة']},
            {'title':'سلوك صديق للطبيعة','type':'lines','items':['أغلق صنبور الماء بعد الاستخدام.','أضع النفايات في مكانها.','أعتني بالنبات دون قطفه.','أراقب الحيوان من مسافة آمنة.']},
            {'title':'طابق الكائن ببيته','type':'boxes','items':['نحلة — 🌼','سمكة — 💧','عصفور — 🌳','أرنب — 🥕']},
            {'title':'ارسم مكانًا أخضر','type':'draw'},
        ]),
    ]
    bundle = OUT/'Lulu_Smart_Skills_Mega_Bundle.zip'
    with zipfile.ZipFile(bundle, 'w', zipfile.ZIP_DEFLATED) as z:
        for path in books:
            z.write(path, path.name)
    print('generated', len(books), 'PDFs and', bundle.name)
    for p in books+[bundle]:
        print(p.name, p.stat().st_size)

if __name__ == '__main__':
    main()
