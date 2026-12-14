for (const group of document.querySelectorAll(".screening")) {
  const el = (s) => group.querySelector(s),
    player = el("video"),
    tracks = [...group.querySelectorAll(".track")];
  let at = 0;
  function select(n) {
    if (n < 0 || n >= tracks.length) return;
    at = n;
    player.pause();
    player.replaceChildren();
    const data = tracks[n].dataset;
    player.src = data.media;
    if (data.poster) player.poster = data.poster;
    else player.removeAttribute("poster");
    player.onplay = () => {
      document.querySelectorAll(".screening video").forEach((v) => {
        if (v !== player) v.pause();
      });
      if (data.vtt && !player.querySelector("track")) {
        const track = document.createElement("track");
        track.kind = "captions";
        track.srclang = document.documentElement.lang;
        track.src = data.vtt;
        track.default = true;
        player.append(track);
        track.track.mode = "showing";
      }
    };
    player.setAttribute("aria-label", data.title);
    el(".now").textContent = data.title;
    el(".about-video").textContent = data.summary;
    el(".prev").disabled = n === 0;
    el(".next").disabled = n === tracks.length - 1;
    tracks.forEach((t, i) =>
      t.setAttribute("aria-current", i === n ? "true" : "false"),
    );
    el("[role=status]").textContent = tracks[n + 1]
      ? group.dataset.en + " · " + tracks[n + 1].dataset.title
      : group.dataset.last;
  }
  tracks.forEach((t, i) => (t.onclick = () => select(i)));
  el(".prev").onclick = () => select(at - 1);
  el(".next").onclick = () => select(at + 1);
  player.onended = () => select(at + 1);

  player.onerror = () =>
    (el("[role=status]").textContent = group.dataset.error);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) player.pause();
  });
  select(
    Math.max(
      0,
      tracks.findIndex((t) => t.dataset.selected),
    ),
  );
}
document.querySelectorAll(".cp textarea").forEach((field) => {
  field.oninput = () => {
    field.style.height = "auto";
    field.style.height = field.scrollHeight + 4 + "px";
  };
});
