#import "workbook-common.typ": *
#import "report-theme.typ": report-theme
#show: report-theme.with(title: "مغامرات لولو: الألوان والأشكال — السلسلة المنقّحة 2026", author: "عالم لولو للصغار", rhythm: "report", body-size: 14pt, running-header: false)
#set text(font: ("Noto Naskh Arabic", "Noto Sans"), size: 14pt, lang: "ar", region: "eg")
#set heading(numbering: none)
#page(margin: (top: 18%, bottom: 16%, x: 2.2cm), numbering: none, header: none)[
  #align(center)[
    #block(fill: terracotta, inset: 12pt, width: 100%)[#text(font: "Noto Sans Arabic", size: 15pt, weight: "bold", fill: white)[عالم لولو للصغار]]
    #v(28pt)
    #text(font: "Noto Sans Arabic", size: 25pt, weight: "bold", fill: sage)[مغامرات لولو: الألوان والأشكال]
    #v(8pt)
    #text(font: "Noto Sans", size: 15pt, fill: terracotta)[Renkler ve Şekiller]
    #v(24pt)
    #text(font: "Noto Color Emoji", size: 48pt)[🔴 🟦 ⭐]
    #v(22pt)
    #card(fill: pale-green, border: sage)[#align(center)[نكتشف اللون والشكل من خلال البحث والرسم والتلوين.]]
    #v(18pt)
    #text(size: 13pt)[للأطفال من 3 إلى 6 سنوات · السلسلة المنقّحة 2026]
  ]
]
#page(numbering: none, header: none)[
  #outline(title: [دليل الأنشطة], indent: 1em)
  #v(0.8em)
  #card(fill: pale-yellow, border: honey)[انطقوا اللون بالعربية، ثم جرّبوا الكلمة التركية. لا توجد إجابة واحدة للرسم؛ الأهم هو الاستكشاف والفرح.]
]
#counter(page).update(1)
= أتعرف إلى الألوان
#v(0.5em)
#grid(columns: (1fr, 1fr), gutter: 10pt,
  card(fill: rgb("#f8c7c7"))[#align(center)[#text(size: 36pt, fill: rgb("#d94b4b"))[●] #linebreak() أحمر · Kırmızı]],
  card(fill: rgb("#c9dff1"))[#align(center)[#text(size: 36pt, fill: rgb("#4e8fc1"))[●] #linebreak() أزرق · Mavi]],
  card(fill: rgb("#fff0b8"))[#align(center)[#text(size: 36pt, fill: rgb("#d8a832"))[●] #linebreak() أصفر · Sarı]],
  card(fill: rgb("#cfe6cf"))[#align(center)[#text(size: 36pt, fill: rgb("#5b9662"))[●] #linebreak() أخضر · Yeşil]],
)
#v(1em)
#card(fill: pale-blue)[ارسم شيئًا من لونك المفضل داخل الإطار.]
#v(0.7em)
#rect(width: 100%, height: 120pt, fill: white, stroke: 1pt + line-color)
#pagebreak()
= أتعرف إلى الأشكال
#v(0.5em)
#grid(columns: (1fr, 1fr), gutter: 10pt,
  card(fill: pale-blue)[#align(center)[#text(size: 38pt, fill: rgb("#5793bd"))[●] #linebreak() دائرة · Daire]],
  card(fill: pale-pink)[#align(center)[#text(size: 38pt, fill: terracotta)[■] #linebreak() مربع · Kare]],
  card(fill: pale-yellow)[#align(center)[#text(size: 38pt, fill: rgb("#d8a832"))[▲] #linebreak() مثلث · Üçgen]],
  card(fill: pale-green)[#align(center)[#text(size: 38pt, fill: rgb("#62896b"))[★] #linebreak() نجمة · Yıldız]],
)
#v(1em)
#card[ارسم دائرة حول المثلث، وخطًا تحت المربع، ثم لوّن النجمة.]
#v(1em)
#rect(width: 100%, height: 120pt, fill: white, stroke: 1pt + line-color)
#pagebreak()
= ابحث عن اللون والشكل
#v(0.5em)
#card(fill: pale-yellow)[ابحثوا في الغرفة عن شيء دائري أحمر، وشيء مربع أزرق، وشيء أخضر. ارسموا واحدًا منها.]
#v(1em)
#grid(columns: (1fr, 1fr), gutter: 10pt,
  rect(width: 100%, height: 120pt, fill: white, stroke: 1pt + line-color),
  rect(width: 100%, height: 120pt, fill: white, stroke: 1pt + line-color),
)
#v(1em)
#small-note[يمكن أن تكون الإجابة مختلفة في كل بيت؛ أخبروا الكبير بما وجدتم.]
#pagebreak()
= أكمل النمط
#v(0.5em)
#align(center)[#text(size: 35pt)[●  ▲  ●  ▲  ●  □  □  □  □]]
#v(1em)
#align(center)[#text(size: 35pt)[■  ■  ★  ■  ■  □  □  □  □]]
#v(1em)
#card(fill: pale-green)[اصنع نمطًا من لونين أو شكلين، ثم دَع شخصًا آخر يخمّن ما يأتي بعده.]
#v(0.8em)
#rect(width: 100%, height: 130pt, fill: white, stroke: 1pt + line-color)
#pagebreak()
= شهادتي
#v(1em)
#card(fill: pale-yellow, border: honey, inset: 18pt)[
  #align(center)[
    #text(font: "Noto Sans Arabic", size: 24pt, weight: "bold", fill: sage)[أحسنت!] \
    #v(0.6em)
    أكملت مغامرة الألوان والأشكال. \
    #v(1em)
    الاسم: #line(length: 55%, stroke: 0.8pt + line-color) \
    #v(0.8em)
    التاريخ: #line(length: 52%, stroke: 0.8pt + line-color) \
    #v(1.2em)
    #text(font: "Noto Color Emoji", size: 30pt)[🌈 ⭐ 🌈]
  ]
]
