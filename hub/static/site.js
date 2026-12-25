for (const field of document.querySelectorAll(".write textarea")) {
  field.addEventListener("input", () => {
    field.style.height = "auto";
    field.style.height = field.scrollHeight + 4 + "px";
  });
}
const ne = document.documentElement.lang === "ne";
const deck = document.querySelector(".scene-list");
if (deck?.querySelector("[data-play]")) {
  const play = deck.querySelector("[data-play]"),
    frames = deck.querySelectorAll("figure");
  let n = 0,
    timer;
  function pause() {
    clearInterval(timer);
    timer = null;
    play.textContent = ne ? "चलाउनुहोस्" : "Play";
  }
  function move(d) {
    frames[n].hidden = true;
    n = (n + d + frames.length) % frames.length;
    frames[n].hidden = false;
    deck.querySelector("[aria-live]").textContent =
      n + 1 + " / " + frames.length;
  }
  deck.querySelectorAll("[data-step]").forEach(
    (btn) =>
      (btn.onclick = () => {
        pause();
        move(Number(btn.dataset.step));
      }),
  );
  play.onclick = () => {
    if (timer) return pause();
    play.textContent = ne ? "रोक्नुहोस्" : "Pause";
    timer = setInterval(() => move(1), 8000);
  };
  deck.addEventListener("focusin", pause);
  deck.addEventListener("mouseenter", pause);
  document.addEventListener("visibilitychange", pause);
}
document.addEventListener(
  "error",
  (e) => {
    if (e.target.matches?.(".photo img")) {
      e.target
        .closest("picture")
        .replaceWith(document.createTextNode(e.target.alt));
    }
  },
  true,
);
document
  .querySelectorAll("[data-print]")
  .forEach((b) => (b.onclick = () => window.print()));
const nav = document.querySelector("#nav"),
  menu = document.querySelector("#menu"),
  drawer = document.querySelector("#drawer");
const marker = document.createComment("main navigation");
nav.before(marker);
const groups = [...nav.querySelectorAll("details")];
function closeMenus(except) {
  groups.forEach((d) => {
    if (d !== except) d.open = false;
  });
}
for (const d of groups) {
  const head = d.querySelector("summary");
  const back = document.createElement("button");
  back.textContent = ne ? "← पछाडि" : "← Back";
  back.className = "secondary back";
  back.onclick = () => {
    d.open = false;
    head.focus();
  };
  d.querySelector(".mega").append(back);
  head.addEventListener("click", () => closeMenus(d));
  head.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      closeMenus(d);
      d.open = true;
      d.querySelector("a").focus();
    }
  });
}
nav.querySelectorAll("a").forEach((a) => {
  if (a.pathname === location.pathname && !a.search && !a.hash) {
    a.setAttribute("aria-current", "page");
    a.closest("details")?.classList.add("here");
  }
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    const d = groups.find((o) => o.open);
    if (d) {
      e.preventDefault();
      closeMenus();
      d.querySelector("summary").focus();
    }
  }
});
for (const ev of ["click", "focusin"])
  document.addEventListener(ev, (e) => {
    if (!nav.contains(e.target)) closeMenus();
  });
menu.onclick = () => {
  document.querySelector("#mobile-links").append(nav);
  menu.setAttribute("aria-expanded", "true");
  drawer.showModal();
  drawer.querySelector("button").focus();
};
drawer.addEventListener("close", () => {
  closeMenus();
  marker.after(nav);
  menu.setAttribute("aria-expanded", "false");
  menu.focus();
});
document.querySelectorAll("[data-open]").forEach(
  (t) =>
    (t.onclick = (e) => {
      e.preventDefault();
      const d = document.getElementById(t.dataset.open);
      if (drawer.open) drawer.close();
      d.showModal();
      if (d.id === "site-search") d.querySelector("input")?.focus();
    }),
);
document
  .querySelectorAll("[data-close]")
  .forEach((b) => (b.onclick = () => b.closest("dialog").close()));
document.querySelectorAll("dialog").forEach((d) =>
  d.addEventListener("click", (e) => {
    if (e.target === d) {
      const r = d.getBoundingClientRect();
      if (
        e.clientX < r.left ||
        e.clientX > r.right ||
        e.clientY < r.top ||
        e.clientY > r.bottom
      )
        d.close();
    }
  }),
);
const foot = matchMedia("(max-width:760px)");
function collapse() {
  document
    .querySelectorAll(".foot-grid details")
    .forEach((d) => (d.open = !foot.matches));
}
collapse();
foot.addEventListener("change", collapse);
window.addEventListener("pageshow", () => {
  document.querySelectorAll("dialog[open]").forEach((d) => d.close());
  closeMenus();
});
const reading = document.querySelector("[data-reading]");
if (reading) {
  const progress = reading.querySelector("progress"),
    status = reading.querySelector("span");
  function update() {
    const max =
      document.querySelector("main").getBoundingClientRect().bottom +
      scrollY -
      innerHeight;
    progress.value = max > 0 ? Math.min(100, (100 * scrollY) / max) : 100;
  }
  window.addEventListener("scroll", update, { passive: true });
  update();
  if (matchMedia("(max-width:850px)").matches)
    document.querySelector(".contents")?.removeAttribute("open");
  const copy = reading.querySelector("[data-copy]"),
    share = reading.querySelector("[data-share]");
  const url = location.origin + location.pathname;
  if (copy)
    copy.onclick = async () => {
      try {
        await navigator.clipboard.writeText(url);
        status.textContent = ne ? "लिङ्क कपी भयो" : "Link copied";
      } catch {
        status.textContent = url;
      }
    };
  if (share && navigator.share) {
    share.hidden = false;
    share.onclick = async () => {
      try {
        await navigator.share({ title: document.title, url });
      } catch (e) {
        if (e.name !== "AbortError") status.textContent = url;
      }
    };
  }
}
const filters = document.querySelector("#library-filters"),
  sheet = document.querySelector("#refine");
if (filters) {
  const parent = filters.parentElement;
  function adjustFilters() {
    if (foot.matches) sheet.append(filters);
    else {
      sheet.close();
      parent.append(filters);
    }
  }
  foot.addEventListener("change", adjustFilters);
  adjustFilters();
}
document.addEventListener("keydown", (e) => {
  if (
    e.key === "Escape" &&
    !e.defaultPrevented &&
    e.target.closest("dialog[open]")
  ) {
    e.preventDefault();
    e.target.closest("dialog").close();
  }
});
document
  .querySelectorAll(".discover,.conditions .directory,#library-filters")
  .forEach((form, index) => {
    const box = form.querySelector("input[name=q]"),
      list = document.createElement("ul"),
      live = document.createElement("span");
    list.id = "choices" + index;
    list.role = "listbox";
    list.hidden = true;
    list.className = "suggest";
    live.setAttribute("aria-live", "polite");
    live.className = "visually-hidden";
    box.setAttribute("role", "combobox");
    box.autocomplete = "off";
    box.setAttribute("aria-autocomplete", "list");
    box.setAttribute("aria-controls", list.id);
    const root = box.closest("label") || form;
    root.append(list, live);
    root.classList.add("suggest-root");
    let timer,
      active = -1,
      abort;
    function hide() {
      clearTimeout(timer);
      abort?.abort();
      list.hidden = true;
      box.setAttribute("aria-expanded", "false");
      box.removeAttribute("aria-activedescendant");
      box.removeAttribute("aria-busy");
      active = -1;
      live.textContent = "";
    }
    hide();
    box.addEventListener("input", () => {
      hide();
      const q = box.value.trim();
      if (!q) return;
      timer = setTimeout(async () => {
        abort = new AbortController();
        const signal = abort.signal;
        box.setAttribute("aria-busy", "true");
        live.textContent = ne ? "खोज्दै" : "Searching";
        try {
          const r = await fetch(
            "/" +
              (ne ? "ne" : "en") +
              "/search/?suggest=1&q=" +
              encodeURIComponent(q),
            { signal },
          );
          const { hits } = await r.json();
          if (signal.aborted) return;
          list.replaceChildren();
          for (const [title, path, group] of hits) {
            if (form.matches(".directory") && !path.includes("/conditions/"))
              continue;
            if (
              form.id === "library-filters" &&
              !path.includes("/library/") &&
              !path.includes("/conditions/")
            )
              continue;
            const opt = document.createElement("li");
            opt.role = "option";
            opt.id = list.id + "-" + list.children.length;
            opt.textContent = title + " · " + group;
            opt.onmousedown = (e) => e.preventDefault();
            opt.onclick = () => {
              if (form.matches(".discover")) location.assign(path);
              else {
                box.value = title;
                hide();
                form.requestSubmit();
              }
            };
            list.append(opt);
          }
          list.hidden = !list.children.length;
          box.setAttribute("aria-expanded", String(!list.hidden));
          live.textContent =
            list.children.length + (ne ? " सुझाव" : " suggestions");
        } catch (e) {
          if (!signal.aborted) hide();
        } finally {
          if (!signal.aborted) box.removeAttribute("aria-busy");
        }
      }, 240);
    });
    box.addEventListener("keydown", (e) => {
      if (e.key === "Tab") {
        hide();
        return;
      }
      if (list.hidden) return;
      if (e.key === "Escape") {
        e.preventDefault();
        hide();
      }
      if (e.key === "Enter" && active >= 0) {
        e.preventDefault();
        list.children[active].click();
      }
      if (["ArrowUp", "ArrowDown"].includes(e.key)) {
        e.preventDefault();
        const count = list.children.length;
        active =
          active < 0
            ? e.key === "ArrowUp"
              ? count - 1
              : 0
            : (active + (e.key === "ArrowUp" ? -1 : 1) + count) % count;
        [...list.children].forEach((el, i) =>
          el.setAttribute("aria-selected", String(i === active)),
        );
        const chosen = list.children[active];
        box.setAttribute("aria-activedescendant", chosen.id);
        chosen.scrollIntoView({ block: "nearest" });
      }
    });
    box.addEventListener("blur", () => setTimeout(hide, 150));
  });
const work = document.querySelector(".work");
if (work) {
  const fields = [...work.querySelectorAll("textarea,input[type=checkbox]")],
    tracker = work.querySelector(".tracker");
  const dirty = () =>
    fields.some((f) => f.checked || (f.type === "textarea" && f.value.length));
  function sync() {
    const done = work.querySelectorAll("input:checked").length,
      meter = tracker.querySelector("progress");
    meter.value = done;
    tracker.querySelector("output").textContent = done + " / " + meter.max;
    document.querySelector("#erase").disabled = !dirty();
  }
  tracker.hidden = false;
  work.addEventListener("input", sync);
  sync();
  window.addEventListener("beforeunload", (e) => {
    if (dirty()) {
      e.preventDefault();
      e.returnValue = true;
    }
  });
  window.addEventListener("pagehide", clearSheet);
  function clearSheet() {
    fields.forEach((f) => {
      if (f.type === "checkbox") f.checked = false;
      else {
        f.value = "";
        f.style.height = "";
      }
    });
    sync();
  }
  document.querySelector("#erase").onclick = () => {
    if (confirm(ne ? "सबै उत्तर मेट्ने हो?" : "Clear all your answers?")) {
      clearSheet();
      fields[0].focus();
    }
  };
  window.addEventListener("beforeprint", () =>
    fields
      .filter((f) => f.type === "textarea")
      .forEach((f) => {
        f.style.height = "auto";
        f.style.height = f.scrollHeight + 5 + "px";
      }),
  );
}
const viewer = document.querySelector("#viewer");
if (viewer) {
  const photos = [...document.querySelectorAll("a.zoom")];
  let at = 0,
    startX = 0;
  function display(n) {
    at = (n + photos.length) % photos.length;
    const link = photos[at],
      img = new Image();
    viewer.querySelector(".view-target").replaceChildren(img);
    img.src = link.href;
    img.alt = link.querySelector("img").alt;
    viewer.querySelector("figcaption").textContent =
      at +
      1 +
      " / " +
      photos.length +
      " · " +
      (link.parentElement.querySelector("figcaption")?.innerText || img.alt);
  }
  photos.forEach(
    (a, i) =>
      (a.onclick = (e) => {
        e.preventDefault();
        display(i);
        viewer.showModal();
      }),
  );
  viewer.querySelectorAll("[data-delta]").forEach((b) => {
    b.hidden = photos.length < 2;
    b.onclick = () => display(at + Number(b.dataset.delta));
  });
  viewer.onkeydown = (e) => {
    if (e.key === "ArrowLeft") display(at - 1);
    if (e.key === "ArrowRight") display(at + 1);
  };
  viewer.ontouchstart = (e) => (startX = e.touches[0].clientX);
  viewer.ontouchend = (e) => {
    const dx = e.changedTouches[0].clientX - startX;
    if (Math.abs(dx) > 70) display(at - Math.sign(dx));
  };
}
const locationsData = document.querySelector("#locations");
if (locationsData) {
  const all = JSON.parse(locationsData.textContent),
    levels = ["province", "district", "municipality", "ward"];
  levels.forEach(
    (name, i) =>
      (document.querySelector("#places select[name=" + name + "]").onchange =
        () => {
          let rows = all;
          levels.forEach((key, j) => {
            const s = document.querySelector(
              "#places select[name=" + key + "]",
            );
            if (j <= i) {
              if (s.value) rows = rows.filter((r) => r[key] === s.value);
            } else {
              s.length = 1;
              [...new Set(rows.map((r) => r[key]).filter(Boolean))]
                .sort()
                .forEach((v) => s.add(new Option(v, v)));
            }
          });
        }),
  );
}
const prefs = document.getElementById("preferences");
if (prefs) {
  const el = (id) => document.getElementById(id),
    root = document.documentElement;
  const key = "dhepe-display-v1",
    path = location.pathname;
  let data = {};
  try {
    data = JSON.parse(localStorage.getItem(key)) || {};
  } catch {
    el("storage-note").textContent = ne
      ? "सङ्ग्रह उपलब्ध छैन"
      : "Local storage unavailable";
  }
  const save = reading?.querySelector("[data-save]");
  const valid = (rows) =>
    Array.isArray(rows)
      ? rows
          .filter(
            (row) =>
              typeof row?.title === "string" &&
              /^\/(en|ne)\/(conditions|library)\/[a-zA-Z0-9-]+\/$/.test(
                row.path,
              ),
          )
          .slice(0, 30)
      : [];
  data.saved = valid(data.saved);
  data.recent = valid(data.recent);
  const entry = {
    path,
    title: document.querySelector("h1")?.textContent.trim().slice(0, 220),
  };
  function renderPrefs(write = true) {
    for (const field of prefs.querySelectorAll("[data-pref]")) {
      const name = field.dataset.pref;
      field.checked = !!data[name];
      root.classList.toggle("mode-" + name, !!data[name]);
      field.onchange = () => {
        data[name] = field.checked;
        renderPrefs();
      };
    }
    el("scale").value = ["100", "125", "150"].includes(data.scale)
      ? data.scale
      : "100";
    root.dataset.scale = el("scale").value;
    el("remember").checked = !!data.remember;
    for (const k of ["saved", "recent"]) {
      const list = el(k);
      list.replaceChildren();
      if (!data[k].length) list.textContent = ne ? "खाली छ" : "No links yet";
      data[k].forEach((item) => {
        const a = document.createElement("a");
        a.href = item.path;
        a.textContent = item.title;
        list.append(a);
      });
    }
    if (save) {
      const on = data.saved.some((x) => x.path === path);
      save.hidden = false;
      save.setAttribute("aria-pressed", String(on));
      save.textContent = on
        ? ne
          ? "हटाउनुहोस्"
          : "Remove saved link"
        : ne
          ? "राख्नुहोस्"
          : "Save link";
    }
    if (write)
      try {
        localStorage.setItem(key, JSON.stringify(data));
      } catch {
        el("storage-note").textContent = ne
          ? "सुरक्षित गर्न सकिएन"
          : "Could not save preferences";
      }
  }
  function remember() {
    data.recent =
      data.remember && save
        ? [entry, ...data.recent.filter((x) => x.path !== path)].slice(0, 10)
        : data.remember
          ? data.recent
          : [];
    renderPrefs();
  }
  if (save)
    save.onclick = () => {
      data.saved = data.saved.some((x) => x.path === path)
        ? data.saved.filter((x) => x.path !== path)
        : [entry, ...data.saved].slice(0, 30);
      renderPrefs();
    };
  el("lite").onchange = () => {
    document.cookie =
      "dhepe_lite=" +
      (el("lite").checked ? "1" : "0") +
      ";Path=/;SameSite=Lax;Max-Age=" +
      (el("lite").checked ? 15552000 : 0) +
      (location.protocol === "https:" ? ";Secure" : "");
  };
  el("defaults").onclick = () => {
    el("lite").checked = false;
    el("lite").onchange();
    data = { saved: data.saved, recent: data.recent, remember: data.remember };
    renderPrefs();
  };
  el("scale").onchange = () => {
    data.scale = el("scale").value;
    renderPrefs();
  };
  el("remember").onchange = () => {
    data.remember = el("remember").checked;
    remember();
  };
  el("forget").onclick = () => {
    data.saved = [];
    data.recent = [];
    data.remember = false;
    renderPrefs();
  };
  if (data.remember && save) remember();
  else renderPrefs(false);
}
document.querySelectorAll("a.lang,.foot-grid a[lang]").forEach((a) =>
  a.addEventListener("click", () => {
    const hash = location.hash;
    a.hash =
      /^#[a-z0-9_-]{1,45}$/i.test(hash) &&
      document.getElementById(hash.slice(1))
        ? hash
        : "";
  }),
);
document.querySelector(".contact [role=alert]")?.focus();
document
  .querySelectorAll(".resources img,.opening .art,.family,.panorama")
  .forEach((img) => {
    function fallback() {
      const note = document.createElement("p");
      note.textContent = img.alt;
      note.className = "notice";
      img.replaceWith(note);
    }
    if (img.complete && !img.naturalWidth) fallback();
    else img.addEventListener("error", fallback, { once: true });
  });
