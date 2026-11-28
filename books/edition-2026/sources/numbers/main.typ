#import "workbook-common.typ": *
#import "report-theme.typ": report-theme
#show: report-theme.with(title: "مغامرات لولو: الأرقام — السلسلة المنقّحة 2026", author: "عالم لولو للصغار", rhythm: "report", body-size: 14pt, running-header: false)
#set text(font: ("Noto Naskh Arabic", "Noto Sans"), size: 14pt, lang: "ar", region: "eg")
#set heading(numbering: none)
#page(margin: (top: 18%, bottom: 16%, x: 2.2cm), numbering: none, header: none)[
  #align(center)[
    #block(fill: sage, inset: 12pt, width: 100%)[#text(font: "Noto Sans Arabic", size: 15pt, weight: "bold", fill: white)[عالم لولو للصغار]]
    #v(28pt)
    #text(font: "Noto Sans Arabic", size: 27pt, weight: "bold", fill: sage)[مغامرات لولو: الأرقام]
    #v(8pt)
    #text(font: "Noto Sans", size: 16pt, fill: terracotta)[Lulu'nun Maceraları · Sayılar]
    #v(24pt)
    #text(font: "Noto Color Emoji", size: 48pt)[1️⃣ 2️⃣ 3️⃣]
    #v(22pt)
    #card(fill: pale-yellow, border: honey)[#align(center)[نتعلم العدّ والأنماط والجمع بخطوات قصيرة ومرحة.]]
    #v(18pt)
    #text(size: 13pt)[للأطفال من 3 إلى 6 سنوات · السلسلة المنقّحة 2026]
  ]
]
#page(numbering: none, header: none)[
  #outline(title: [دليل الأنشطة], indent: 1em)
  #v(0.8em)
  #card(fill: pale-green, border: sage)[اقرؤوا العدد بالعربية، ثم قولوا اسمه بالتركية. المسوا كل صورة مرة واحدة، وخذوا استراحة قصيرة عند التعب.]
]
#counter(page).update(1)
= أعدّ من واحد إلى خمسة
#v(0.5em)
#text(size: 15pt)[عدّوا الأشياء ثم اكتبوا الرقم المناسب.]
#v(0.8em)
#grid(columns: (1fr, 1fr), gutter: 10pt,
  card(fill: pale-pink)[#align(center)[● #h(0.4em) ● #v(0.6em) العدد: #line(length: 24%, stroke: 0.7pt + line-color)]],
  card(fill: pale-yellow)[#align(center)[● #h(0.4em) ● #h(0.4em) ● #v(0.6em) العدد: #line(length: 24%, stroke: 0.7pt + line-color)]],
  card(fill: pale-blue)[#align(center)[● #h(0.4em) ● #h(0.4em) ● #h(0.4em) ● #v(0.6em) العدد: #line(length: 24%, stroke: 0.7pt + line-color)]],
  card(fill: pale-green)[#align(center)[● #h(0.4em) ● #h(0.4em) ● #h(0.4em) ● #h(0.4em) ● #v(0.6em) العدد: #line(length: 24%, stroke: 0.7pt + line-color)]],
)
#pagebreak()
= أتعرف إلى الأرقام
#v(0.5em)
#card(fill: pale-blue)[#align(center)[#text(size: 34pt, fill: terracotta)[1   2   3   4   5   6   7   8   9   10]]]
#v(1em)
#text(size: 16pt, weight: "bold")[تتبّع الأرقام:]
#v(0.6em)
#dotted-trace("١   ٢   ٣   ٤   ٥", size: 35pt)
#v(0.5em)
#dotted-trace("6   7   8   9   10", size: 32pt)
#pagebreak()
= أكمل النمط
#v(0.5em)
#card(fill: pale-yellow)[انظر إلى النمط، ثم ارسم ما يأتي بعده.]
#v(1em)
#align(center)[#text(size: 35pt)[●  ▲  ●  ▲  ●  □  □  □  □]]
#v(1em)
#align(center)[#text(size: 35pt)[1  2  1  2  1  □  □  □  □]]
#v(1.2em)
#rect(width: 100%, height: 120pt, fill: white, stroke: 1pt + line-color)
#pagebreak()
= مسائل صغيرة
#v(0.5em)
#card(fill: pale-green)[مع لولو، نضيف ونفكر بهدوء. ارسموا أو استخدموا أصابعكم للمساعدة.]
#v(1em)
#card(fill: pale-pink)[#align(center)[● ● + ● = □  □]]
#v(0.8em)
#card(fill: pale-blue)[#align(center)[★ ★ ★ + ★ = □  □]]
#v(0.8em)
#card(fill: pale-yellow)[#align(center)[لديك 5 أقلام، أعطيتَ صديقك قلمًا واحدًا. كم بقي؟ □  □]]
#pagebreak()
= ارسم وعدّ
#v(0.5em)
#card(fill: pale-blue)[ارسم أربع كرات وثلاث نجوم، ثم اكتب العدد الكلي هنا:]
#v(0.8em)
#rect(width: 100%, height: 220pt, fill: white, stroke: 1pt + line-color)
#v(0.8em)
#text(size: 16pt, weight: "bold")[العدد الكلي: #line(length: 25%, stroke: 0.8pt + line-color)]
#pagebreak()
= شهادة إنجاز
#v(1em)
#card(fill: pale-yellow, border: honey, inset: 18pt)[
  #align(center)[
    #text(font: "Noto Sans Arabic", size: 24pt, weight: "bold", fill: sage)[أحسنت!] \
    #v(0.6em)
    أكملت مغامرة الأرقام خطوةً خطوة. \
    #v(1em)
    الاسم: #line(length: 55%, stroke: 0.8pt + line-color) \
    #v(0.8em)
    التاريخ: #line(length: 52%, stroke: 0.8pt + line-color) \
    #v(1.2em)
    #text(font: "Noto Color Emoji", size: 30pt)[🌟 🌟 🌟]
  ]
]
