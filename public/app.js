/* K-12 Tech Watch: board, incident pages and About-page definitions.
 *
 * Safety: every piece of incident text is placed with textContent, never as HTML,
 * and only http(s) links become clickable. The Content-Security-Policy blocks
 * inline and outside scripts as a second line of defense.
 */
"use strict";

// Status and severity definitions live here, not in the data file, so the daily AI
// update can't change them. The About page reads them from here too.
const STATUS = {
  LIVE: { label: "Live", css: "status-live", def: "Impact is happening now." },
  RESEARCHING: { label: "Researching", css: "status-researching", def: "Reported, but the scope or cause is unclear and impact is not ongoing." },
  ADDRESSING: { label: "Addressing", css: "status-addressing", def: "Contained or understood; recovery, investigation or notification is under way." },
  RESOLVED: { label: "Resolved", css: "status-resolved", def: "No open action remains for school districts." },
};
const ACTIVE = ["LIVE", "RESEARCHING", "ADDRESSING"];
const SEVERITY = {
  5: { label: "Critical", crit: "Confirmed student or staff data exposure at a widely used K-12 vendor, or an actively exploited flaw common in schools that needs action within 48 hours." },
  4: { label: "High", crit: "Likely data exposure, or a core school platform (student information, learning management, testing, Google Workspace, Microsoft 365) down for hours during school hours." },
  3: { label: "Moderate", crit: "Relevant to K-12, with limited or unconfirmed impact on schools. An attack on a single district is rated 3 or lower." },
  2: { label: "Low", crit: "Indirect effect on schools." },
  1: { label: "FYI", crit: "No expected school impact; tracked for context." },
};
const STALE_AFTER_DAYS = 2;
const SITE_TITLE = "K-12 Tech Watch";

// ---------------------------------------------------------------- small helpers

/** Build an element. Children may be strings (added as text, never HTML) or nodes. */
function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") node.className = v;
    else if (k === "text") node.textContent = v;
    else node.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children.flat()) {
    if (c === null || c === undefined || c === false) continue;
    node.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return node;
}

const MONTHS = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."];
const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

function parseISO(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ""));
  return m ? new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])) : null;
}
/** "2026-12-15" -> "Dec. 15, 2026" (AP style). */
function fmtDate(iso, withDay) {
  const d = parseISO(iso);
  if (!d) return String(iso || "");
  const text = `${MONTHS[d.getMonth()]} ${d.getDate()}, ${d.getFullYear()}`;
  return withDay ? `${DAYS[d.getDay()]}, ${text}` : text;
}
function daysBetween(fromIso, to) {
  const a = parseISO(fromIso);
  if (!a) return Infinity;
  const b = new Date(to.getFullYear(), to.getMonth(), to.getDate());
  return Math.round((b - a) / 86400000);
}
function safeHref(url) {
  try {
    const u = new URL(url);
    return u.protocol === "https:" || u.protocol === "http:" ? u.href : null;
  } catch (e) {
    return null;
  }
}
function sentence(t) { return t ? t.charAt(0).toUpperCase() + t.slice(1) : t; }
function plural(n, one, many) { return `${n} ${n === 1 ? one : many}`; }

function meter(level, large) {
  const lvl = SEVERITY[level] ? level : 0;
  const m = el("span", { class: `meter s${lvl}${large ? " large" : ""}`, "aria-hidden": "true" });
  for (let i = 0; i < 5; i++) m.append(el("i"));
  return m;
}
function sevText(level) {
  const s = SEVERITY[level];
  return s ? `Severity ${level} · ${s.label}` : "Severity not yet rated";
}

// ---------------------------------------------------------------- data

let DATA = null;

const STATES = [
  ["AL", "Alabama"], ["AK", "Alaska"], ["AZ", "Arizona"], ["AR", "Arkansas"], ["CA", "California"], ["CO", "Colorado"],
  ["CT", "Connecticut"], ["DE", "Delaware"], ["DC", "District of Columbia"], ["FL", "Florida"], ["GA", "Georgia"],
  ["HI", "Hawaii"], ["ID", "Idaho"], ["IL", "Illinois"], ["IN", "Indiana"], ["IA", "Iowa"], ["KS", "Kansas"],
  ["KY", "Kentucky"], ["LA", "Louisiana"], ["ME", "Maine"], ["MD", "Maryland"], ["MA", "Massachusetts"],
  ["MI", "Michigan"], ["MN", "Minnesota"], ["MS", "Mississippi"], ["MO", "Missouri"], ["MT", "Montana"],
  ["NE", "Nebraska"], ["NV", "Nevada"], ["NH", "New Hampshire"], ["NJ", "New Jersey"], ["NM", "New Mexico"],
  ["NY", "New York"], ["NC", "North Carolina"], ["ND", "North Dakota"], ["OH", "Ohio"], ["OK", "Oklahoma"],
  ["OR", "Oregon"], ["PA", "Pennsylvania"], ["RI", "Rhode Island"], ["SC", "South Carolina"], ["SD", "South Dakota"],
  ["TN", "Tennessee"], ["TX", "Texas"], ["UT", "Utah"], ["VT", "Vermont"], ["VA", "Virginia"], ["WA", "Washington"],
  ["WV", "West Virginia"], ["WI", "Wisconsin"], ["WY", "Wyoming"], ["PR", "Puerto Rico"],
];
const STATE_NAME = Object.fromEntries(STATES);
const STATE_KEY = "k12tw-state";

// The state filter can come from the link (?state=NY) or from this browser's last choice.
function initialState() {
  const fromLink = (new URLSearchParams(location.search).get("state") || "").toUpperCase();
  if (STATE_NAME[fromLink]) return fromLink;
  try { const saved = localStorage.getItem(STATE_KEY) || ""; return STATE_NAME[saved] ? saved : ""; } catch { return ""; }
}
function rememberState(code) {
  try { code ? localStorage.setItem(STATE_KEY, code) : localStorage.removeItem(STATE_KEY); } catch { /* storage blocked */ }
  const url = new URL(location.href);
  code ? url.searchParams.set("state", code) : url.searchParams.delete("state");
  history.replaceState(null, "", url);
}
function whereText(i) {
  if (i.scope === "national") return "National";
  if (i.scope === "worldwide") return "Worldwide";
  return (i.states || []).map((c) => STATE_NAME[c] || c).join(", ") || i.region;
}

const filters = { q: "", state: initialState(), k12: false, sev3: false, changed: false };

function visible(list) { return list.filter((i) => !i.withdrawn); }
function changedInLastUpdate(i) { return Boolean(i.changed_on) && i.changed_on === DATA.generated; }

function matches(i) {
  if (filters.state && i.scope === "state" && !(i.states || []).includes(filters.state)) return false;
  if (filters.k12 && !i.k12_relevant) return false;
  if (filters.sev3 && !(i.severity >= 3)) return false;
  if (filters.changed && !changedInLastUpdate(i)) return false;
  if (filters.q) {
    const hay = [i.title, i.briefing, i.sector, i.region, i.affected].join(" ").toLowerCase();
    if (!hay.includes(filters.q.toLowerCase())) return false;
  }
  return true;
}
const bySeverityThenNewest = (a, b) => (b.severity || 0) - (a.severity || 0) || String(b.started).localeCompare(String(a.started));

// ---------------------------------------------------------------- board

function entryItem(i) {
  const st = STATUS[i.status];
  const meta = el("p", { class: "entry-meta" },
    el("span", { class: "sev-text" }, meter(i.severity), " ", sevText(i.severity)),
    el("span", {}, i.sector),
    el("span", {}, whereText(i)),
    i.k12_relevant ? el("span", { class: "tag" }, "K-12 relevant") : null,
    i.started ? el("span", {}, `Started ${fmtDate(i.started)}`) : null,
    el("span", {}, `Updated ${fmtDate(i.last_updated)}`),
    changedInLastUpdate(i) ? el("span", { class: "tag tag-change" }, i.change === "new" ? "New" : "Updated") : null,
  );
  return el("li", {}, el("article", { class: `entry ${st ? st.css : ""}` },
    el("h3", {}, el("a", { href: `#/i/${encodeURIComponent(i.id)}` }, i.title)),
    el("p", { class: "entry-brief" }, i.briefing),
    meta,
  ));
}

function renderBoardSkeleton(main) {
  const active = visible(DATA.incidents).filter((i) => ACTIVE.includes(i.status));
  const counts = Object.fromEntries(ACTIVE.map((s) => [s, active.filter((i) => i.status === s).length]));
  const urgent = active.filter((i) => i.severity >= 4).sort(bySeverityThenNewest);
  const changed = visible(DATA.incidents).filter(changedInLastUpdate).length;

  const parts = [`${plural(counts.LIVE, "live incident", "live incidents")}`];
  if (counts.RESEARCHING) parts.push(`${counts.RESEARCHING} being researched`);
  parts.push(`${counts.ADDRESSING} being addressed`);
  const line = `${parts.slice(0, -1).join(", ")} and ${parts[parts.length - 1]}.`;

  const briefing = el("section", { class: "briefing", "aria-labelledby": "briefing-line" },
    el("p", { class: "briefing-date" }, `Briefing for ${fmtDate(DATA.generated, true)}`),
    el("h1", { class: "briefing-line", id: "briefing-line" }, sentence(line)),
    urgent.length ? el("div", { class: "attention" },
      el("h2", {}, urgent.length === 1 ? "Read this one first:" : "Read these first:"),
      el("ul", {}, urgent.map((i) => el("li", {},
        el("a", { href: `#/i/${encodeURIComponent(i.id)}` }, i.title), ` (${SEVERITY[i.severity].label})`))),
    ) : null,
    changed ? el("p", { class: "note attention" }, `${plural(changed, "incident was", "incidents were")} added or changed in the latest update.`) : null,
  );

  const search = el("input", { type: "search", id: "q", autocomplete: "off", value: filters.q });
  const toggle = (id, label, key) => {
    const box = el("input", { type: "checkbox", id, checked: filters[key] });
    box.addEventListener("change", () => { filters[key] = box.checked; paintBoard(); });
    return el("label", { for: id }, box, label);
  };
  search.addEventListener("input", () => { filters.q = search.value.trim(); paintBoard(); });

  const stateSelect = el("select", { id: "f-state", "aria-describedby": "f-state-help" },
    el("option", { value: "" }, "All states"),
    STATES.map(([code, name]) => el("option", { value: code }, name)));
  stateSelect.value = filters.state;
  const stateHelp = el("p", { class: "help", id: "f-state-help" });
  const paintStateHelp = () => {
    quickNY.hidden = filters.state === "NY";
    stateHelp.textContent = filters.state
      ? `Showing ${STATE_NAME[filters.state]} incidents plus national and worldwide ones that can affect any district.`
      : "Choose your state to hide other states' local incidents.";
  };
  stateSelect.addEventListener("change", () => {
    filters.state = stateSelect.value; rememberState(filters.state); paintStateHelp(); paintBoard();
  });
  const quickNY = el("button", { type: "button", class: "quick" }, "Show New York");
  quickNY.addEventListener("click", () => { stateSelect.value = "NY"; stateSelect.dispatchEvent(new Event("change")); stateSelect.focus(); });
  paintStateHelp();

  const controls = el("div", { class: "controls" },
    el("div", { class: "state" },
      el("label", { for: "f-state" }, "Your state"),
      el("div", { class: "state-row" }, stateSelect, quickNY),
      stateHelp),
    el("div", { class: "search" }, el("label", { for: "q" }, "Search incidents, vendors and sectors"), search),
    el("fieldset", { class: "toggles" }, el("legend", {}, "Filters"),
      toggle("f-k12", "K-12 relevant only", "k12"),
      toggle("f-sev", "Severity 3 and above", "sev3"),
      toggle("f-changed", "Changed in last update", "changed")),
  );

  main.replaceChildren(
    briefing,
    controls,
    el("p", { class: "result-count", id: "result-count", role: "status", "aria-live": "polite" }),
    el("div", { class: "board", id: "board" }),
    el("details", { class: "archive", id: "archive" }, el("summary", { id: "archive-summary" }), el("ol", { id: "archive-list" })),
  );
  paintBoard();
}

function paintBoard() {
  const all = visible(DATA.incidents);
  const shown = all.filter(matches);

  document.getElementById("board").replaceChildren(...ACTIVE.map((s) => {
    const st = STATUS[s];
    const list = shown.filter((i) => i.status === s).sort(bySeverityThenNewest);
    return el("section", { class: `column ${st.css}`, "aria-labelledby": `col-${s}` },
      el("div", { class: "column-head" },
        el("h2", { id: `col-${s}` }, st.label, el("span", { class: "count" }, `(${list.length})`)),
        el("p", {}, st.def)),
      list.length ? el("ol", { class: "entries" }, list.map(entryItem)) : el("p", { class: "empty" }, "Nothing here right now."),
    );
  }));

  const resolved = shown.filter((i) => i.status === "RESOLVED")
    .sort((a, b) => String(b.resolved_on || b.last_updated).localeCompare(String(a.resolved_on || a.last_updated)));
  document.getElementById("archive-summary").textContent = `Resolved / archive (${resolved.length})`;
  document.getElementById("archive-list").replaceChildren(...(resolved.length ? resolved.map((i) => el("li", {},
    el("span", { class: "when" }, fmtDate(i.resolved_on || i.last_updated)),
    el("a", { href: `#/i/${encodeURIComponent(i.id)}` }, i.title),
    el("span", { class: "sector" }, i.sector),
  )) : [el("li", {}, el("span", { class: "note" }, "Nothing here right now."))]));

  const activeShown = shown.filter((i) => ACTIVE.includes(i.status)).length;
  const activeAll = all.filter((i) => ACTIVE.includes(i.status)).length;
  const filtered = filters.q || filters.state || filters.k12 || filters.sev3 || filters.changed;
  document.getElementById("result-count").textContent = filtered
    ? `Showing ${activeShown} of ${activeAll} active incidents and ${resolved.length} resolved.`
    : "";
}

// ---------------------------------------------------------------- incident page

function section(title, ...content) {
  return el("section", {}, el("h2", {}, title), ...content);
}
function list(items, empty, ordered) {
  return items && items.length ? el(ordered ? "ol" : "ul", {}, items.map((t) => el("li", {}, t))) : el("p", { class: "note" }, empty || "Not yet known.");
}
function sourceLink(s) {
  const href = safeHref(s && s.url);
  return href ? el("a", { href, target: "_blank", rel: "noopener noreferrer" }, s.title || href) : el("span", {}, `${(s && s.title) || "Source"} (link unavailable)`);
}

async function copyDraft(button, pre) {
  try {
    if (!navigator.clipboard || !window.isSecureContext) throw new Error("clipboard unavailable");
    await navigator.clipboard.writeText(pre.textContent);
    button.textContent = "Copied";
    setTimeout(() => { button.textContent = "Copy draft"; }, 1800);
  } catch (e) {
    button.textContent = "Select the text to copy";
    const range = document.createRange();
    range.selectNodeContents(pre);
    const sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
  }
}

function renderDetail(main, id) {
  const back = el("a", { class: "back", href: "#/" }, "Back to the board");
  const i = DATA.incidents.find((x) => x.id === id);

  if (!i) {
    document.title = `Incident not found | ${SITE_TITLE}`;
    main.replaceChildren(back, el("div", { class: "notice" },
      el("h1", { tabindex: "-1" }, "Incident not found"),
      el("p", {}, "This link doesn't match any incident. It may have been mistyped. Go back to the board to see current incidents.")));
    return;
  }
  if (i.withdrawn) {
    document.title = `Withdrawn | ${SITE_TITLE}`;
    main.replaceChildren(back, el("div", { class: "notice" },
      el("h1", { tabindex: "-1" }, "This entry was withdrawn"),
      el("p", {}, `Withdrawn on ${fmtDate(i.withdrawn.date)}: ${i.withdrawn.reason}`)));
    return;
  }

  const st = STATUS[i.status] || { label: i.status, css: "" };
  document.title = `${i.title} | ${SITE_TITLE}`;

  const rep = i.reporting || {};
  const drafts = (i.draft_comms || []).map((d) => {
    const pre = el("pre", {}, d.body);
    const btn = el("button", { type: "button", class: "copy" }, "Copy draft");
    btn.addEventListener("click", () => copyDraft(btn, pre));
    return el("section", { class: "draft" }, el("h3", {}, d.title), el("p", { class: "for" }, `For: ${d.audience}`), pre, btn);
  });
  const timeline = (i.updates || []).slice().sort((a, b) => String(b.date).localeCompare(String(a.date)));

  main.replaceChildren(back, el("div", { class: `detail ${st.css}` },
    el("header", { class: "detail-head" },
      el("span", { class: "badge" }, st.label),
      el("h1", { tabindex: "-1" }, i.title)),

    el("aside", { class: "glance", "aria-labelledby": "glance-h" },
      el("h2", { id: "glance-h" }, "At a glance"),
      el("p", { class: "glance-sev" }, meter(i.severity, true), `${i.severity} of 5 (${(SEVERITY[i.severity] || {}).label || "not rated"})`),
      el("p", { class: "glance-why" }, sentence(String(i.severity_why || "").replace(/^\d\s+\w+:\s*/, ""))),
      el("dl", {},
        el("dt", {}, "Sector and region"), el("dd", {}, `${i.sector}; ${i.region}`),
        el("dt", {}, "When"), el("dd", {}, i.date_text),
        el("dt", {}, "Where it stands"), el("dd", {}, i.status_note),
        el("dt", {}, "Last updated"), el("dd", {}, fmtDate(i.last_updated))),
    ),

    el("div", { class: "article" },
      section("Briefing", el("p", { class: "lead" }, i.briefing)),
      section("Facts", list(i.facts)),
      section("Stated cause", el("p", {}, i.stated_cause || "Not yet known.")),
      section("Systems or data affected", el("p", {}, i.affected || "Not yet known.")),
      section("State or federal reporting",
        el("p", {}, rep.summary || "Not yet known."),
        rep.items && rep.items.length ? el("ul", {}, rep.items.map((r) => el("li", {},
          el("span", { class: "jurisdiction" }, `${r.jurisdiction}: `), r.text,
          r.source ? [" ", "(", sourceLink(r.source), ")"] : null))) : null),
      section("Next steps", list(i.next_steps, "No specific steps yet.")),
      section("Draft communications", drafts.length ? drafts
        : el("p", { class: "note" }, "Draft messages are added when an incident is likely to affect schools.")),
      section("Timeline", timeline.length ? el("ol", { class: "timeline" }, timeline.map((u) =>
        el("li", {}, el("time", { datetime: u.date }, fmtDate(u.date)), u.text))) : el("p", { class: "note" }, "No updates yet.")),
      section("Sources", list((i.sources || []).map(sourceLink), "No sources listed.")),
    ),
  ));
}

// ---------------------------------------------------------------- routing and start-up

function route() {
  const main = document.getElementById("main");
  const m = /^#\/i\/(.+)$/.exec(location.hash);
  if (m) {
    renderDetail(main, decodeURIComponent(m[1]));
    window.scrollTo(0, 0);
    const h1 = main.querySelector("h1");
    if (h1) h1.focus({ preventScroll: true });
  } else {
    document.title = SITE_TITLE;
    renderBoardSkeleton(main);
  }
}

function showStaleBanner() {
  const age = daysBetween(DATA.generated, new Date());
  if (age > STALE_AFTER_DAYS) {
    document.getElementById("stale-text").textContent =
      `This page has not been updated since ${fmtDate(DATA.generated)}. Information may be out of date.`;
    document.getElementById("stale").hidden = false;
  }
}

async function startBoard() {
  const main = document.getElementById("main");
  try {
    const res = await fetch("data/incidents.json", { cache: "no-cache" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    DATA = await res.json();
  } catch (e) {
    main.replaceChildren(el("div", { class: "notice" },
      el("h1", {}, "The briefing couldn't be loaded"),
      el("p", {}, "Refresh the page to try again. If it keeps happening, use the correction link at the bottom of the page to let us know.")));
    return;
  }
  showStaleBanner();
  window.addEventListener("hashchange", route);
  route();
}

function fillAboutPage() {
  const statusList = document.getElementById("status-defs");
  if (statusList) {
    for (const [key, s] of Object.entries(STATUS)) {
      statusList.append(el("dt", {}, el("span", { class: `badge ${s.css}` }, s.label)), el("dd", {}, s.def));
    }
  }
  const sevList = document.getElementById("severity-defs");
  if (sevList) {
    for (const level of [5, 4, 3, 2, 1]) {
      const s = SEVERITY[level];
      sevList.append(el("dt", {}, meter(level), `${level} · ${s.label}`), el("dd", {}, s.crit));
    }
  }
}

document.addEventListener("DOMContentLoaded", () => {
  if (document.body.dataset.page === "about") fillAboutPage();
  else startBoard();
});
