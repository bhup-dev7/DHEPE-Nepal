(() => {
  const np = document.documentElement.lang === "ne";
  const label = (en, ne) => (np ? ne : en);
  const narrow = matchMedia("(max-width: 680px)");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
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
  const deck = document.querySelector(".scene-list");
  if (deck?.querySelector("[data-play]")) {
    const frames = [...deck.querySelectorAll("figure")];
    const play = deck.querySelector("[data-play]");
    let n = 0,
      timer,
      manualPlay = false,
      paused = motion.matches || navigator.connection?.saveData;
    function schedule() {
      clearInterval(timer);
      play.textContent = paused
        ? label("Play", "चलाउनुहोस्")
        : label("Pause", "रोक्नुहोस्");
      if (
        !paused &&
        !document.hidden &&
        (manualPlay || !deck.matches(":hover,:focus-within"))
      )
        timer = setInterval(() => move(1, false), 9000);
    }
    function move(delta, manual = true) {
      if (manual) paused = true;
      frames[n].hidden = true;
      n = (n + delta + frames.length) % frames.length;
      const frame = frames[n],
        info = frame.dataset;
      frame.hidden = false;
      document.querySelector(".intro [data-headline]").textContent =
        info.headline;
      document.querySelector(".intro [data-intro]").textContent = info.intro;
      const cta = document.querySelector(".hero-action");
      cta.href = info.href;
      cta.textContent = info.action;
      const counter = deck.querySelector("[aria-live]");
      counter.setAttribute("aria-live", manual ? "polite" : "off");
      counter.textContent = n + 1 + " / " + frames.length;
      if (!motion.matches)
        frame.animate([{ opacity: 0.65 }, { opacity: 1 }], { duration: 220 });
      schedule();
    }
    deck
      .querySelectorAll("[data-step]")
      .forEach((btn) => (btn.onclick = () => move(+btn.dataset.step)));
    play.onclick = () => {
      paused = !paused;
      manualPlay = !paused;
      schedule();
    };
    deck.addEventListener("keydown", (e) => {
      if (["ArrowLeft", "ArrowRight"].includes(e.key)) {
        e.preventDefault();
        move(e.key === "ArrowRight" ? 1 : -1);
      }
    });
    for (const ev of ["mouseenter", "mouseleave", "focusin", "focusout"])
      deck.addEventListener(ev, () => {
        manualPlay = false;
        setTimeout(schedule, 0);
      });
    document.addEventListener("visibilitychange", schedule);
    motion.addEventListener("change", () => {
      paused = true;
      schedule();
    });
    swipe(deck, move);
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
