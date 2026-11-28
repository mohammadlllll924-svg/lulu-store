#import "workbook-common.typ": *
#import "report-theme.typ": report-theme
#show: report-theme.with(title: "مغامرات لولو: الحيوانات والكلمات — السلسلة المنقّحة 2026", author: "عالم لولو للصغار", rhythm: "report", body-size: 14pt, running-header: false)
#set text(font: ("Noto Naskh Arabic", "Noto Sans"), size: 14pt, lang: "ar", region: "eg")
#set heading(numbering: none)
#page(margin: (top: 18%, bottom: 16%, x: 2.2cm), numbering: none, header: none)[
  #align(center)[
    #block(fill: sage, inset: 12pt, width: 100%)[#text(font: "Noto Sans Arabic", size: 15pt, weight: "bold", fill: white)[عالم لولو للصغار]]
    #v(28pt)
    #text(font: "Noto Sans Arabic", size: 25pt, weight: "bold", fill: sage)[مغامرات لولو: الحيوانات والكلمات]
    #v(8pt)
    #text(font: "Noto Sans", size: 15pt, fill: terracotta)[Hayvanlar ve Kelimeler]
    #v(24pt)
    #text(font: "Noto Color Emoji", size: 48pt)[🐱 🐘 🐟]
    #v(22pt)
    #card(fill: pale-blue, border: sage)[#align(center)[نتعرّف إلى الحيوانات وبيئاتها وكلماتها من خلال المطابقة والرسم.]]
    #v(18pt)
    #text(size: 13pt)[للأطفال من 3 إلى 6 سنوات · السلسلة المنقّحة 2026]
  ]
]
#page(numbering: none, header: none)[
  #outline(title: [دليل الأنشطة], indent: 1em)
  #v(0.8em)
  #card(fill: pale-yellow, border: honey)[اقرؤوا الاسم بالعربية ثم بالتركية. يمكن للطفل تقليد صوت الحيوان أو رسم مكان يعيش فيه.]
]
#counter(page).update(1)
= حيوانات حولنا
#v(0.5em)
#grid(columns: (1fr, 1fr), gutter: 10pt,
  word-card("قطة", "Kedi", "Cat", icon: "🐱"),
  word-card("فيل", "Fil", "Elephant", icon: "🐘"),
  word-card("سمكة", "Balık", "Fish", icon: "🐟"),
  word-card("طائر", "Kuş", "Bird", icon: "🐦"),
)
#pagebreak()
= أين يعيش الحيوان؟
#v(0.5em)
#card(fill: pale-green)[صل كل حيوان بالمكان الذي يناسبه: البحر، السماء، الغابة، أو البيت.]
#v(1em)
#grid(columns: (1fr, 1fr), gutter: 10pt,
  card(fill: pale-blue)[#align(center)[#text(font: "Noto Color Emoji", size: 30pt)[🐟] #linebreak() البحر · Deniz]],
  card(fill: pale-yellow)[#align(center)[#text(font: "Noto Color Emoji", size: 30pt)[🐦] #linebreak() السماء · Gökyüzü]],
  card(fill: pale-green)[#align(center)[#text(font: "Noto Color Emoji", size: 30pt)[🐘] #linebreak() الغابة · Orman]],
  card(fill: pale-pink)[#align(center)[#text(font: "Noto Color Emoji", size: 30pt)[🐱] #linebreak() البيت · Ev]],
)
#v(1em)
#small-note[تحدثوا عن مكان آخر يمكن أن يحبّه الحيوان.]
#pagebreak()
= ماذا يأكل؟
#v(0.5em)
#card(fill: pale-yellow)[تخيّل طعامًا تحبه الحيوانات، ثم ارسمه في الإطار.]
#v(1em)
#rect(width: 100%, height: 220pt, fill: white, stroke: 1pt + line-color)
#v(0.8em)
#text(size: 16pt, weight: "bold")[اسم الحيوان: #line(length: 38%, stroke: 0.8pt + line-color)]
#v(0.7em)
#text(size: 16pt, weight: "bold")[طعامه: #line(length: 48%, stroke: 0.8pt + line-color)]
#pagebreak()
= أكمل الكلمات
#v(0.5em)
#card(fill: pale-blue)[أكمل الحرف الأول، ثم اقرأ الكلمة بالعربية والتركية.]
#v(1em)
#grid(columns: (1fr, 1fr), gutter: 10pt,
  card(fill: cream)[#align(center)[ـطة · Kedi · Cat]],
  card(fill: cream)[#align(center)[ـيل · Fil · Elephant]],
  card(fill: cream)[#align(center)[ـمكة · Balık · Fish]],
  card(fill: cream)[#align(center)[ـائر · Kuş · Bird]],
)
#v(1.2em)
#rect(width: 100%, height: 120pt, fill: white, stroke: 1pt + line-color)
#pagebreak()
= ارسم صديقًا
#v(0.5em)
#card(fill: pale-green)[ارسم حيوانًا تتمنى أن تراه، وأضف إليه مكانًا آمنًا وطعامًا مناسبًا.]
#v(0.8em)
#rect(width: 100%, height: 250pt, fill: white, stroke: 1pt + line-color)
#pagebreak()
= شهادتي
#v(1em)
#card(fill: pale-yellow, border: honey, inset: 18pt)[
  #align(center)[
    #text(font: "Noto Sans Arabic", size: 24pt, weight: "bold", fill: sage)[أحسنت!] \
    #v(0.6em)
    أكملت مغامرة الحيوانات والكلمات. \
    #v(1em)
    الاسم: #line(length: 55%, stroke: 0.8pt + line-color) \
    #v(0.8em)
    التاريخ: #line(length: 52%, stroke: 0.8pt + line-color) \
    #v(1.2em)
    #text(font: "Noto Color Emoji", size: 30pt)[🌟 🐾 🌟]
  ]
]
