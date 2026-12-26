(() => {
  const np = document.documentElement.lang === "ne";
  const label = (en, ne) => (np ? ne : en);
  const narrow = matchMedia("(max-width: 680px)");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  // The linked first frame stays in place if playback is unavailable or disabled.
  const logo = document.querySelector(".header-brand img[data-animation]");
  if (logo && !navigator.connection?.saveData) {
    const still = document.querySelector('[data-pref="still"]');
    let activeClip;
    function syncLogo() {
      if (motion.matches || still?.checked) {
        activeClip?.pause();
        activeClip?.remove();
        activeClip = null;
        return;
      }
      if (activeClip) return;
      const clip = document.createElement("video");
      activeClip = clip;
      clip.muted = true;
      clip.loop = true;
      clip.playsInline = true;
      clip.disablePictureInPicture = true;
      clip.setAttribute("aria-hidden", "true");
      clip.poster = logo.src;
      clip.src = logo.dataset.animation;
      const fallback = () => {
        clip.remove();
        if (activeClip === clip) activeClip = null;
      };
      clip.addEventListener("error", fallback, { once: true });
      logo.after(clip);
      clip.play().catch(fallback);
    }
    motion.addEventListener("change", syncLogo);
    still?.addEventListener("change", syncLogo);
    syncLogo();
  }

  const focal = () =>
    document.querySelectorAll("img[data-desktop]").forEach((img) => {
      img.style.objectPosition = narrow.matches
        ? img.dataset.mobile
        : img.dataset.desktop;
    });
  focal();
  narrow.addEventListener("change", focal);

  function swipe(el, action) {
    let start;
    el.addEventListener(
      "touchstart",
      (e) => {
        start = e.touches.length === 1 ? e.touches[0] : null;
      },
      { passive: true },
    );
    el.addEventListener("touchcancel", () => {
      start = null;
    });
    el.addEventListener(
      "touchend",
      (e) => {
        if (!start) return;
        const dx = e.changedTouches[0].clientX - start.clientX;
        const dy = e.changedTouches[0].clientY - start.clientY;
        start = null;
        if (Math.abs(dx) > 65 && Math.abs(dx) > 2 * Math.abs(dy))
          action(-Math.sign(dx));
      },
      { passive: true },
    );
  }
  const highlights = document.querySelector(".highlights");
  if (highlights) {
    const strip = highlights.querySelector(".highlight-strip");
    const nav = highlights.querySelector(".highlight-links");
    const panels = [...strip.children];
    let index = 0;
    let timer;
    let paused = motion.matches || navigator.connection?.saveData;
    let visible = false;
    const buttons = [...nav.querySelectorAll("a")].map((link, i) => {
      const button = document.createElement("button");
      button.textContent = link.textContent;
      button.onclick = () => show(i);
      link.replaceWith(button);
      return button;
    });
    const toggle = document.createElement("button");
    nav.append(toggle);
    function schedule() {
      clearTimeout(timer);
      toggle.textContent = paused ? label("Play", "चलाउनुहोस्") : label("Pause", "रोक्नुहोस्");
      if (visible && !paused && !document.hidden && !strip.matches(":focus-within"))
        timer = setTimeout(() => show((index + 1) % panels.length), 6000);
    }
    function highlight(i) {
      index = i;
      buttons.forEach((button, j) => {
        button.setAttribute("aria-pressed", String(j === index));
        panels[j].inert = j !== index;
      });
      schedule();
    }
    function show(i) {
      strip.scrollTo({
        left: strip.clientWidth * i,
        behavior: motion.matches ? "instant" : "smooth",
      });
      highlight(i);
    }
    strip.addEventListener("scroll", () => {
      const i = Math.round(strip.scrollLeft / strip.clientWidth);
      if (panels[i] && i !== index) highlight(i);
    });
    strip.addEventListener("focusin", schedule);
    strip.addEventListener("focusout", () => setTimeout(schedule, 0));
    toggle.onclick = () => {
      paused = !paused;
      schedule();
    };
    motion.addEventListener("change", () => {
      paused = true;
      schedule();
    });
    document.addEventListener("visibilitychange", schedule);
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      schedule();
    }).observe(strip);
    highlight(0);
  }
  // Progressive controls shared by the photo deck and the manual visit prompts.
  function controls(container, count, step, play) {
    const bar = document.createElement("div");
    bar.className = "step-controls";
    const position = document.createElement("span");
    const format = new Intl.NumberFormat(np ? "ne-NP" : "en");
    function update(index) {
      position.textContent = format.format(index + 1) + " / " + format.format(count);
    }
    function arrow(direction, name) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = direction < 0 ? "←" : "→";
      button.setAttribute("aria-label", name);
      button.onclick = () => step(direction);
      return button;
    }
    if (play) bar.append(play);
    bar.append(
      arrow(-1, play ? label("Previous photo", "अघिल्लो तस्बिर") : label("Previous question", "अघिल्लो प्रश्न")),
      position,
      arrow(1, play ? label("Next photo", "अर्को तस्बिर") : label("Next question", "अर्को प्रश्न")),
    );
    bar.addEventListener("keydown", (event) => {
      if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
        event.preventDefault();
        step(event.key === "ArrowLeft" ? -1 : 1);
      }
    });
    container.append(bar);
    swipe(container, step);
    update(0);
    return update;
  }
  const questions = document.querySelector(".visit-questions");
  if (questions) {
    const cards = [...questions.querySelectorAll(".question")];
    let index = 0;
    if (cards.length > 1) {
      const update = controls(questions, cards.length, (step) => {
        cards[index].inert = true;
        index = (index + step + cards.length) % cards.length;
        cards[index].inert = false;
        update(index);
      });
      cards.forEach((card, i) => {
        card.inert = i !== 0;
        card.hidden = false;
      });
    }
  }
  const deck = document.querySelector(".scene-list");
  if (deck?.querySelectorAll("figure").length > 1) {
    const frames = [...deck.querySelectorAll("figure")];
    const play = document.createElement("button");
    play.type = "button";
    play.className = "story-toggle";
    const status = document.createElement("span");
    let update;
    if (deck.hasAttribute("data-controls")) {
      update = controls(deck, frames.length, browse, play);
      status.className = "visually-hidden";
      status.setAttribute("role", "status");
      deck.append(status);
    } else {
      // Older offline photo reviews load this script with their own styles.
      deck.append(play);
      swipe(deck, browse);
      play.addEventListener("keydown", (event) => {
        if (event.key === "ArrowLeft" || event.key === "ArrowRight")
          browse(event.key === "ArrowLeft" ? -1 : 1);
      });
    }
    const intro = document.querySelector(".opening .intro");
    const cycle = 6000;
    // Size both lines of copy to the tallest translation at the current width.
    function stableCopy(key) {
      const box = intro.querySelector("[data-" + key + "]");
      box.classList.add("story-copy");
      const current = document.createElement("span");
      current.textContent = box.textContent;
      box.replaceChildren(current);
      for (const frame of frames) {
        const measure = document.createElement("span");
        measure.setAttribute("aria-hidden", "true");
        measure.textContent = frame.dataset[key];
        box.append(measure);
      }
      return current;
    }
    const headline = stableCopy("headline");
    const summary = stableCopy("intro");
    frames.forEach((frame, i) => {
      frame.inert = i !== 0;
      frame.hidden = false;
    });
    deck.classList.add("rotating");
    let n = 0,
      timer,
      manualPlay = false,
      hovering = false,
      visible = false,
      paused = Boolean(motion.matches || navigator.connection?.saveData || document.documentElement.classList.contains('mode-still'));
    function schedule() {
      clearTimeout(timer);
      play.textContent = paused
        ? label("Play", "चलाउनुहोस्")
        : label("Pause", "रोक्नुहोस्");
      play.setAttribute("aria-label", paused
        ? label("Play slideshow", "स्लाइड चलाउनुहोस्")
        : label("Pause slideshow", "स्लाइड रोक्नुहोस्"));
      if (
        visible && !paused && !document.hidden &&
        !intro.matches(":focus-within") &&
        (manualPlay || (!hovering && !deck.matches(":focus-within")))
      )
        timer = setTimeout(() => move(1), cycle);
    }
    function move(delta) {
      frames[n].inert = true;
      n = (n + delta + frames.length) % frames.length;
      const frame = frames[n],
        info = frame.dataset;
      frame.inert = false;
      headline.textContent = info.headline;
      summary.textContent = info.intro;
      const cta = document.querySelector(".hero-action");
      cta.href = info.href;
      cta.textContent = info.action;
      update?.(n);
      schedule();
    }
    function browse(delta) {
      paused = true;
      manualPlay = false;
      move(delta);
      status.textContent = frames[n].querySelector("figcaption").textContent;
    }
    play.onclick = () => {
      paused = !paused;
      manualPlay = !paused;
      schedule();
    };
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      schedule();
    }).observe(deck);
    for (const ev of ["pointerenter", "pointerleave"])
      deck.addEventListener(ev, (event) => {
        if (event.pointerType !== "mouse") return;
        hovering = ev === "pointerenter";
        manualPlay = false;
        schedule();
      });
    for (const ev of ["focusin", "focusout"])
      deck.closest(".opening").addEventListener(ev, () => {
        manualPlay = false;
        setTimeout(schedule, 0);
      });
    document.addEventListener("visibilitychange", schedule);
    function pause() {
      paused = true;
      manualPlay = false;
      schedule();
    }
    motion.addEventListener("change", pause);
    document.querySelector('[data-pref="still"]')?.addEventListener("change", pause);
    schedule();
  }
  document.querySelectorAll("[data-full]").forEach((btn) => {
    const target = btn.closest("dialog, .book");
    if (!document.fullscreenEnabled || target.matches("dialog")) {
      btn.onclick = () => {
        const on = target.classList.toggle("wide-view");
        btn.textContent = on
          ? label("Restore", "फर्कनुहोस्")
          : label("Full screen", "पूरा स्क्रिन");
      };
      target.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && target.classList.contains("wide-view"))
          btn.click();
      });
    } else {
      btn.onclick = async () => {
        try {
          if (document.fullscreenElement) await document.exitFullscreen();
          else await target.requestFullscreen();
        } catch {
          target.classList.toggle("wide-view");
        }
      };
      document.addEventListener("fullscreenchange", () => {
        btn.textContent = document.fullscreenElement
          ? label("Exit full screen", "फर्कनुहोस्")
          : label("Full screen", "पूरा स्क्रिन");
      });
    }
  });
  const book = document.querySelector("#book");
  if (!book) return;
  const img = book.querySelector("#print-page"),
    pane = book.querySelector(".paper-window");
  let zoom = 1;
  function fit(mode) {
    zoom =
      mode === "page"
        ? Math.min(
            1,
            (innerHeight * 0.66 * img.naturalWidth) /
              (img.naturalHeight * pane.clientWidth),
          )
        : mode === "width"
          ? 1
          : Math.min(4, Math.max(0.5, zoom + (mode === "in" ? 0.25 : -0.25)));
    img.style.width = 100 * zoom + "%";
    img.style.maxWidth = "none";
    book.querySelector("output").textContent = Math.round(zoom * 100) + "%";
  }
  book
    .querySelectorAll("[data-zoom]")
    .forEach((b) => (b.onclick = () => fit(b.dataset.zoom)));
  const turn = (d) => book.querySelector('[data-turn="' + d + '"]')?.click();
  swipe(pane, (d) => {
    if (zoom <= 1) turn(d);
  });
  book.addEventListener("keydown", (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === "+" || e.key === "-") {
      e.preventDefault();
      fit(e.key === "+" ? "in" : "out");
    }
    if (zoom <= 1 && ["ArrowLeft", "ArrowRight"].includes(e.key)) {
      e.preventDefault();
      turn(e.key === "ArrowRight" ? 1 : -1);
    }
  });
  const copy = document.querySelector("[data-book-copy]"),
    note = document.querySelector("#book-note");
  if (copy)
    copy.onclick = async () => {
      try {
        await navigator.clipboard.writeText(location.href);
        note.textContent = label("Link copied", "लिङ्क कपी भयो");
      } catch {
        note.textContent = location.href;
      }
    };
  const share = document.querySelector("[data-book-share]");
  if (share && navigator.share) {
    share.hidden = false;
    share.onclick = async () => {
      try {
        await navigator.share({ url: location.href, title: document.title });
      } catch (e) {
        if (e.name !== "AbortError") note.textContent = location.href;
      }
    };
  }
  document.querySelectorAll("a[download]").forEach((a) =>
    a.addEventListener("click", () => {
      note.textContent = label("Download requested", "डाउनलोड अनुरोध गरियो");
    }),
  );
  const printSet = document.querySelector(".print-set");
  if (printSet)
    Promise.all([...printSet.querySelectorAll("img")].map((i) => i.decode()))
      .then(() => window.print())
      .catch(() => {
        note.textContent = label(
          "Reload before printing",
          "छाप्नुअघि पृष्ठ पुनः खोल्नुहोस्",
        );
      });
})();
