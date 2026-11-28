(() => {
  const root = document.getElementById("mini-game");
  if (!root) return;

  const quizRounds = {
    letters_colors: [
      { prompt: "أي حرف تبدأ به كلمة أَرْنَب؟ 🐰", answer: "أ", options: ["أ", "ب", "م"] },
      { prompt: "ما لون الشمس؟ ☀️", answer: "أصفر", options: ["أزرق", "أصفر", "أخضر"] },
      { prompt: "أي حرف تبدأ به كلمة قِطّ؟ 🐱", answer: "ق", options: ["ق", "ش", "ت"] },
      { prompt: "ما لون العشب؟ 🌿", answer: "أخضر", options: ["أحمر", "أخضر", "بنفسجي"] },
    ],
    worksheets: [
      { prompt: "ما الشكل الذي يكمل النمط؟ 🔴 🔵 🔴 🔵 …", answer: "🔴", options: ["🔴", "🟩", "⭐"] },
      { prompt: "كم نجمة نحتاج لتصبح لدينا 4؟ ⭐ ⭐ ⭐ …", answer: "⭐", options: ["⭐", "🐟", "🌼"] },
      { prompt: "أي شكل مختلف عن المجموعة؟ 🔺 🔺 🟦 🔺", answer: "🟦", options: ["🔺", "🟦", "🔺"] },
      { prompt: "ما الذي يأتي بعد: صغير، كبير، صغير، …؟", answer: "كبير", options: ["كبير", "صغير", "دائري"] },
    ],
    brave_bear: [
      { prompt: "استيقظ الدب الصغير على صوت رعد. ما الشعور الذي قد يحس به؟", answer: "الخوف", options: ["الخوف", "الملل", "العطش"] },
      { prompt: "ماذا يفعل إذا شعر بالخوف؟", answer: "يخبر شخصاً كبيراً يثق به", options: ["يخبر شخصاً كبيراً يثق به", "يخرج وحده في العاصفة", "يخفي شعوره دائماً"] },
      { prompt: "أي جملة لطيفة يقولها لنفسه؟", answer: "أستطيع طلب المساعدة", options: ["أستطيع طلب المساعدة", "يجب ألا أخاف أبداً", "لن أخبر أحداً"] },
    ],
    numbers: [
      { prompt: "عدّوا التفاحات: 🍎 🍎 🍎 — كم تفاحة؟", answer: "٣", options: ["٢", "٣", "٤"] },
      { prompt: "عدّوا النجوم: ⭐ ⭐ ⭐ ⭐ ⭐ — كم نجمة؟", answer: "٥", options: ["٤", "٥", "٦"] },
      { prompt: "ما العدد الذي يأتي بعد ٦؟", answer: "٧", options: ["٥", "٧", "٩"] },
      { prompt: "لدى لولو كرتان وأخذت واحدة أخرى. كم أصبح معها؟", answer: "٣", options: ["٢", "٣", "٤"] },
    ],
    colors_shapes: [
      { prompt: "اختاروا الشكل الأحمر: 🔵 🔺 🟢", answer: "🔺", options: ["🔵", "🔺", "🟢"] },
      { prompt: "أي صورة تشبه الدائرة؟", answer: "⚪", options: ["⚪", "🔺", "🟦"] },
      { prompt: "ما لون المربع الأزرق؟ 🟦", answer: "أزرق", options: ["أزرق", "أصفر", "أخضر"] },
      { prompt: "اختاروا الشكل الذي له ثلاثة أضلاع.", answer: "🔺", options: ["⚪", "🔺", "🟦"] },
    ],
    animals: [
      { prompt: "من يحب العيش قرب الماء؟ 🦆", answer: "البطة", options: ["البطة", "القطة", "الأرنب"] },
      { prompt: "أي حيوان يأكل الجزر غالباً؟ 🥕", answer: "الأرنب", options: ["الأرنب", "السمكة", "العصفور"] },
      { prompt: "أين تعيش السمكة؟ 🐟", answer: "في الماء", options: ["في الماء", "في العش", "في الحديقة"] },
      { prompt: "أي حيوان يقول مواء؟", answer: "القطة", options: ["القطة", "البقرة", "البطة"] },
    ],
  };

  const flashcards = [
    { emoji: "🍎", ar: "تفاحة", tr: "Elma", en: "Apple" },
    { emoji: "☀️", ar: "شمس", tr: "Güneş", en: "Sun" },
    { emoji: "🐈", ar: "قطة", tr: "Kedi", en: "Cat" },
    { emoji: "🐕", ar: "كلب", tr: "Köpek", en: "Dog" },
    { emoji: "📘", ar: "كتاب", tr: "Kitap", en: "Book" },
    { emoji: "⚽", ar: "كرة", tr: "Top", en: "Ball" },
    { emoji: "🌼", ar: "زهرة", tr: "Çiçek", en: "Flower" },
    { emoji: "💧", ar: "ماء", tr: "Su", en: "Water" },
  ];

  const feedback = root.querySelector("[data-game-feedback]");
  const setFeedback = (message, tone = "") => {
    if (!feedback) return;
    feedback.textContent = message;
    feedback.dataset.tone = tone;
  };

  if (root.dataset.gameType === "coloring") {
    let selectedColor = root.querySelector("[data-color]")?.dataset.color || "#e7b75c";
    const swatches = [...root.querySelectorAll("[data-color]")];
    const targets = [...root.querySelectorAll("[data-colorable]")];
    targets.forEach((target) => {
      target.dataset.originalFill = target.getAttribute("fill") || "#fffdf8";
      target.dataset.originalStroke = target.getAttribute("stroke") || "";
      target.addEventListener("click", () => {
        if (target.dataset.colorMode === "stroke") {
          target.setAttribute("stroke", selectedColor);
        } else {
          target.setAttribute("fill", selectedColor);
        }
        setFeedback("رائع! اختاروا جزءاً آخر، أو غيّروا اللون متى أحببتم.", "success");
      });
      target.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          target.click();
        }
      });
    });
    swatches.forEach((swatch) => {
      swatch.addEventListener("click", () => {
        selectedColor = swatch.dataset.color;
        swatches.forEach((item) => item.setAttribute("aria-pressed", String(item === swatch)));
        setFeedback(`اخترتم اللون ${swatch.getAttribute("aria-label")}. اضغطوا على الرسم للتلوين.`);
      });
    });
    root.querySelector('[data-action="reset-coloring"]')?.addEventListener("click", () => {
      targets.forEach((target) => {
        target.setAttribute("fill", target.dataset.originalFill);
        if (target.dataset.originalStroke) {
          target.setAttribute("stroke", target.dataset.originalStroke);
        }
      });
      setFeedback("عاد الرسم أبيضَ كما كان. اختاروا لوناً وابدؤوا من جديد.");
    });
    return;
  }

  if (root.dataset.gameType === "flashcards") {
    let cardIndex = 0;
    let speechTimers = [];
    const cancelSpeech = () => {
      speechTimers.forEach((timer) => window.clearTimeout(timer));
      speechTimers = [];
      if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    };
    const renderCard = () => {
      const card = flashcards[cardIndex];
      root.querySelector("[data-flashcard-emoji]").textContent = card.emoji;
      root.querySelector("[data-flashcard-ar]").textContent = card.ar;
      root.querySelector("[data-flashcard-tr]").textContent = card.tr;
      root.querySelector("[data-flashcard-en]").textContent = card.en;
      setFeedback(`البطاقة ${cardIndex + 1} من ${flashcards.length} — سمّوا الصورة بالعربية والتركية والإنجليزية.`);
    };
    root.querySelector('[data-action="flash-prev"]')?.addEventListener("click", () => {
      cancelSpeech();
      cardIndex = (cardIndex - 1 + flashcards.length) % flashcards.length;
      renderCard();
    });
    root.querySelector('[data-action="flash-next"]')?.addEventListener("click", () => {
      cancelSpeech();
      cardIndex = (cardIndex + 1) % flashcards.length;
      renderCard();
    });
    root.querySelector('[data-action="flash-speak"]')?.addEventListener("click", () => {
      if (!("speechSynthesis" in window)) {
        setFeedback("إمكان النطق غير متاح في هذا المتصفح؛ يمكنكم قراءة الكلمات على البطاقة.");
        return;
      }
      cancelSpeech();
      const card = flashcards[cardIndex];
      [[card.ar, "ar-SA"], [card.tr, "tr-TR"], [card.en, "en-US"]].forEach(([word, lang], index) => {
        const utterance = new SpeechSynthesisUtterance(word);
        utterance.lang = lang;
        utterance.rate = 0.82;
        speechTimers.push(window.setTimeout(() => window.speechSynthesis.speak(utterance), index * 850));
      });
      setFeedback("استمعوا إلى الكلمات بالترتيب: العربية، ثم التركية، ثم الإنجليزية.", "success");
    });
    renderCard();
    return;
  }

  const rounds = quizRounds[root.dataset.gameType];
  if (!rounds) return;

  const progress = root.querySelector("[data-game-progress]");
  const scoreDisplay = root.querySelector("[data-game-score]");
  const prompt = root.querySelector("[data-game-prompt]");
  const optionsContainer = root.querySelector("[data-game-options]");
  const restartButton = root.querySelector('[data-action="restart-quiz"]');
  let roundIndex = 0;
  let score = 0;
  let nextRoundTimer;

  const renderRound = () => {
    window.clearTimeout(nextRoundTimer);
    if (roundIndex >= rounds.length) {
      progress.textContent = "اكتملت اللعبة";
      scoreDisplay.textContent = `النجوم ${score} من ${rounds.length}`;
      prompt.textContent = "أحسنتم يا أصدقاء لولو! انتهت اللعبة بنجاح.";
      optionsContainer.replaceChildren();
      setFeedback("يمكنكم اللعب مرة أخرى متى أحببتم.", "success");
      restartButton.hidden = false;
      return;
    }
    const round = rounds[roundIndex];
    progress.textContent = `الجولة ${roundIndex + 1} من ${rounds.length}`;
    scoreDisplay.textContent = `النجوم ${score}`;
    prompt.textContent = round.prompt;
    restartButton.hidden = true;
    setFeedback("");
    optionsContainer.replaceChildren();
    round.options.forEach((option) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "answer-option";
      button.textContent = option;
      button.addEventListener("click", () => {
        if (option === round.answer) {
          optionsContainer.querySelectorAll("button").forEach((choice) => {
            choice.disabled = true;
          });
          score += 1;
          roundIndex += 1;
          setFeedback("إجابة صحيحة! أحسنتم.", "success");
          nextRoundTimer = window.setTimeout(renderRound, 650);
        } else {
          setFeedback("قريب! جرّبوا خياراً آخر، أنتم تقتربون.", "try-again");
        }
      });
      optionsContainer.append(button);
    });
  };

  restartButton?.addEventListener("click", () => {
    roundIndex = 0;
    score = 0;
    renderRound();
  });
  renderRound();
})();
