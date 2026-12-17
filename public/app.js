/* EdTech Security Watcher: board, incident pages and About-page definitions.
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
const SITE_TITLE = "EdTech Security Watcher";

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

/** The severity tag: a colored block with the level number and its label. */
function sevTag(level, size) {
  const s = SEVERITY[level];
  return el("span", { class: `sev sev-${s ? level : 0}${size ? ` sev-${size}` : ""}` },
    el("span", { class: "vh" }, "Severity "),
    el("b", {}, s ? String(level) : "?"),
    el("span", { class: "sev-label" }, s ? s.label : "Not rated"));
}

// ---------------------------------------------------------------- data

let DATA = null;
let STATE_LINKS = null;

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
/** "Read these first" lists only incidents added to the tracker in the last week, counted from the briefing date. */
const RECENT_DAYS = 7;
function addedRecently(i) {
  const days = (Date.parse(DATA.generated) - Date.parse(i.added)) / 86400000;
  return days >= 0 && days < RECENT_DAYS;
}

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

function changeFlag(i) {
  return changedInLastUpdate(i) ? el("span", { class: "flag flag-change" }, i.change === "new" ? "New today" : "Updated today") : null;
}

function entryItem(i) {
  const st = STATUS[i.status];
  return el("li", {}, el("article", { class: `row ${st ? st.css : ""}` },
    sevTag(i.severity),
    el("div", { class: "row-body" },
      el("h3", {}, el("a", { href: `#/i/${encodeURIComponent(i.id)}` }, i.title), changeFlag(i)),
      el("p", { class: "row-brief" }, i.briefing),
      el("p", { class: "row-meta" },
        el("span", { class: "where" }, whereText(i)),
        el("span", {}, i.sector),
        i.k12_relevant ? el("span", { class: "flag" }, "K-12 relevant") : null)),
    el("p", { class: "row-dates" },
      i.started ? el("span", {}, `Started ${fmtDate(i.started)}`) : null,
      el("span", {}, `Updated ${fmtDate(i.last_updated)}`)),
  ));
}

function renderBoardSkeleton(main) {
  const search = el("input", { type: "search", id: "q", autocomplete: "off", value: filters.q, placeholder: "Vendor, product or district" });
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
  const quickNY = el("button", { type: "button", class: "quick" }, "Show New York");
  stateSelect.addEventListener("change", () => {
    filters.state = stateSelect.value; rememberState(filters.state); paintBoard();
  });
  quickNY.addEventListener("click", () => { stateSelect.value = "NY"; stateSelect.dispatchEvent(new Event("change")); stateSelect.focus(); });

  const briefing = el("section", { class: "briefing", "aria-labelledby": "briefing-line" },
    el("p", { class: "briefing-date" }, `Briefing for ${fmtDate(DATA.generated, true)}`),
    el("h1", { class: "briefing-line", id: "briefing-line" }),
    el("div", { class: "state" },
      el("label", { for: "f-state" }, "Your state"),
      stateSelect, quickNY,
      el("p", { class: "help", id: "f-state-help" })),
    el("div", { class: "start", id: "start" }),
  );

  const viewArchive = el("button", { type: "button", class: "link-button", id: "view-archive" });
  viewArchive.addEventListener("click", openArchive);

  const controls = el("div", { class: "controls" },
    el("div", { class: "search" }, el("label", { for: "q" }, "Search"), search),
    el("fieldset", { class: "toggles" }, el("legend", {}, "Show only"),
      toggle("f-k12", "K-12 relevant", "k12"),
      toggle("f-sev", "Severity 3 and above", "sev3"),
      toggle("f-changed", "Changed today", "changed")),
    el("div", { class: "result-line" },
      el("p", { class: "result-count", id: "result-count", role: "status", "aria-live": "polite" }),
      viewArchive),
  );

  main.replaceChildren(
    briefing,
    controls,
    el("div", { class: "board", id: "board" }),
    el("details", { class: "archive", id: "archive" },
      el("summary", { id: "archive-summary" }),
      el("p", { class: "archive-note" }, "Incidents that are over, newest first. Each page keeps its full record, drafts and sources."),
      el("ol", { id: "archive-list" })),
  );
  document.getElementById("archive").addEventListener("toggle", labelArchive);
  paintBoard();
}

/** The archive button says what it will do: show or hide. */
function labelArchive() {
  const box = document.getElementById("archive");
  const n = box.dataset.count || "0";
  document.getElementById("archive-summary").textContent = box.open ? "Hide resolved incidents" : `Show resolved incidents (${n})`;
}

/** Open the archive from the shortcut near the top and move to it. */
function openArchive() {
  const box = document.getElementById("archive");
  box.open = true;
  box.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
  document.getElementById("archive-summary").focus({ preventScroll: true });
}

/** Headline, state note and "start with these" follow the state choice only, not the other filters. */
function paintBriefing(all) {
  const inState = all.filter((i) => !filters.state || i.scope !== "state" || (i.states || []).includes(filters.state));
  const active = inState.filter((i) => ACTIVE.includes(i.status));
  const counts = Object.fromEntries(ACTIVE.map((s) => [s, active.filter((i) => i.status === s).length]));
  const parts = [plural(counts.LIVE, "live incident", "live incidents")];
  if (counts.RESEARCHING) parts.push(`${counts.RESEARCHING} being researched`);
  parts.push(`${counts.ADDRESSING} being addressed`);
  const line = `${parts.slice(0, -1).join(", ")} and ${parts[parts.length - 1]}`;
  document.getElementById("briefing-line").textContent = filters.state
    ? `For ${STATE_NAME[filters.state]} schools: ${line}.`
    : `${sentence(line)}.`;

  document.querySelector(".quick").hidden = filters.state === "NY";
  document.getElementById("f-state-help").textContent = filters.state
    ? `Includes national and worldwide incidents that can affect any district.`
    : "Choose your state to hide other states' local incidents.";

  const urgent = active.filter((i) => i.severity >= 4 && addedRecently(i)).sort(bySeverityThenNewest);
  const changed = inState.filter(changedInLastUpdate).length;
  document.getElementById("start").replaceChildren(...[
    el("h2", {}, urgent.length === 1 ? "Read this one first" : "Read these first"),
    el("p", { class: "start-scope" }, `Severity 4 and 5, added in the past ${RECENT_DAYS} days.`),
    urgent.length
      ? el("ul", {}, urgent.map((i) => el("li", {},
        sevTag(i.severity, "mini"), el("a", { href: `#/i/${encodeURIComponent(i.id)}` }, i.title))))
      : el("p", {}, `Nothing rated severity 4 or 5 was added in the past ${RECENT_DAYS} days.`),
    changed ? el("p", { class: "note" }, `${plural(changed, "incident was", "incidents were")} added or changed in today's update.`) : null,
  ].filter(Boolean));
}

const SECTION_TITLE = { LIVE: "Live now", RESEARCHING: "Being researched", ADDRESSING: "Being addressed" };
const EMPTY_TEXT = { LIVE: "No live incidents right now.", RESEARCHING: "Nothing is being researched right now.", ADDRESSING: "Nothing is being addressed right now." };

function paintBoard() {
  const all = visible(DATA.incidents);
  const shown = all.filter(matches);
  paintBriefing(all);

  document.getElementById("board").replaceChildren(...ACTIVE.map((s) => {
    const st = STATUS[s];
    const list = shown.filter((i) => i.status === s).sort(bySeverityThenNewest);
    return el("section", { class: `group ${st.css}`, "aria-labelledby": `col-${s}` },
      el("div", { class: "group-head" },
        el("h2", { id: `col-${s}` }, SECTION_TITLE[s], el("span", { class: "count" }, String(list.length))),
        el("p", {}, st.def)),
      list.length ? el("ol", { class: "rows" }, list.map(entryItem)) : el("p", { class: "empty" }, EMPTY_TEXT[s]),
    );
  }));

  const resolved = shown.filter((i) => i.status === "RESOLVED")
    .sort((a, b) => String(b.resolved_on || b.last_updated).localeCompare(String(a.resolved_on || a.last_updated)));
  document.getElementById("archive").dataset.count = String(resolved.length);
  labelArchive();
  const viewArchive = document.getElementById("view-archive");
  viewArchive.hidden = !resolved.length;
  viewArchive.textContent = `See resolved incidents (${resolved.length})`;
  document.getElementById("archive-list").replaceChildren(...(resolved.length ? resolved.map((i) => el("li", {},
    sevTag(i.severity, "mini"),
    el("a", { href: `#/i/${encodeURIComponent(i.id)}` }, i.title),
    el("span", { class: "when" }, `Resolved ${fmtDate(i.resolved_on || i.last_updated)}`),
  )) : [el("li", { class: "empty" }, "Nothing here right now.")]));

  const activeShown = shown.filter((i) => ACTIVE.includes(i.status)).length;
  const activeAll = all.filter((i) => ACTIVE.includes(i.status)).length;
  const filtered = filters.q || filters.state || filters.k12 || filters.sev3 || filters.changed;
  document.getElementById("result-count").textContent = filtered
    ? `Showing ${activeShown} of ${activeAll} active incidents and ${resolved.length} resolved.`
    : `${activeAll} active incidents and ${resolved.length} resolved.`;
}

// ---------------------------------------------------------------- incident page

function list(items, empty, ordered) {
  return items && items.length ? el(ordered ? "ol" : "ul", {}, items.map((t) => el("li", {}, t))) : el("p", { class: "note" }, empty || "Not yet known.");
}
const KIND_LABEL = { education: "Student data breach reporting", cyber: "Cyber incident reporting", attorney_general: "Attorney general breach notice" };

/** Where schools in the visitor's chosen state report incidents, from data/state-reporting.json. */
function stateReporting() {
  if (!STATE_LINKS) return null;
  const box = (...kids) => el("div", { class: "your-state" }, ...kids);
  if (!filters.state) {
    return box(el("h3", {}, "Your state's reporting links"),
      el("p", {}, "Choose your state on the board to see where your state's schools report data breaches and cyber incidents. ",
        el("a", { href: "#/" }, "Choose your state")));
  }
  const name = STATE_NAME[filters.state];
  const entry = STATE_LINKS.states && STATE_LINKS.states[filters.state];
  const links = ((entry && entry.links) || []).filter((l) => safeHref(l.url));
  if (!links.length) {
    return box(el("h3", {}, `Reporting in ${name}`),
      el("p", {}, `We have not found an official reporting page for ${name} yet. Check with your state education department, and use the correction link at the bottom of the page if you know of one.`));
  }
  return box(el("h3", {}, `Reporting in ${name}`),
    el("ul", { class: "state-links" }, links.map((l) => el("li", {},
      el("span", { class: "kind" }, KIND_LABEL[l.kind] || "State agency"),
      el("a", { href: safeHref(l.url), target: "_blank", rel: "noopener noreferrer" }, l.title),
      el("span", { class: "agency" }, l.agency),
      l.note ? el("p", {}, l.note) : null))),
    STATE_LINKS.checked ? el("p", { class: "note" }, `Links reviewed ${fmtDate(STATE_LINKS.checked)}. Requirements change, so confirm on the agency's page. Change your state on the board.`) : null);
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
  const drafts = (i.draft_comms || []).map((d, n) => {
    const pre = el("pre", {}, d.body);
    const btn = el("button", { type: "button", class: "copy" }, "Copy draft");
    btn.addEventListener("click", () => copyDraft(btn, pre));
    return el("details", { class: "draft", open: n === 0 },
      el("summary", {}, el("span", { class: "for" }, d.audience), el("span", { class: "draft-title" }, d.title),
        el("span", { class: "draft-toggle", "aria-hidden": "true" },
          el("span", { class: "when-closed" }, "Show draft"), el("span", { class: "when-open" }, "Hide draft"))),
      el("div", { class: "draft-body" }, pre, btn));
  });
  const timeline = (i.updates || []).slice().sort((a, b) => String(b.date).localeCompare(String(a.date)));

  const parts = [
    ["briefing", "Briefing", el("p", { class: "lead" }, i.briefing)],
    ["next-steps", "Next steps", list(i.next_steps, "No specific steps yet.")],
    ["drafts", "Draft communications", drafts.length ? [el("p", { class: "note" }, "Templates to adapt. Fill in the bracketed parts and check them against your own policies before sending."), ...drafts]
      : el("p", { class: "note" }, "Draft messages are added when an incident is likely to affect schools.")],
    ["reporting", "State or federal reporting",
      el("p", {}, rep.summary || "Not yet known."),
      el("p", { class: "note" }, "General information, not legal advice. Requirements vary by state and contract; confirm yours with counsel."),
      stateReporting(),
      rep.items && rep.items.length ? el("ul", { class: "reporting" }, rep.items.map((r) => el("li", {},
        el("span", { class: "jurisdiction" }, r.jurisdiction), el("span", {}, r.text,
        r.source ? [" (", sourceLink(r.source), ")"] : null)))) : null],
    ["facts", "Facts", list(i.facts)],
    ["cause", "Stated cause", el("p", {}, i.stated_cause || "Not yet known.")],
    ["affected", "Systems or data affected", el("p", {}, i.affected || "Not yet known.")],
    ["timeline", "Timeline", timeline.length ? el("ol", { class: "timeline" }, timeline.map((u) =>
      el("li", {}, el("time", { datetime: u.date }, fmtDate(u.date)), u.text))) : el("p", { class: "note" }, "No updates yet.")],
    ["sources", "Sources", list((i.sources || []).map(sourceLink), "No sources listed.")],
  ];
  const jump = el("nav", { class: "jump", "aria-label": "On this page" },
    el("ul", {}, parts.filter(([id]) => ["next-steps", "drafts", "reporting", "timeline", "sources"].includes(id))
      .map(([id, title]) => el("li", {}, el("a", { href: `#/i/${encodeURIComponent(i.id)}`, "data-target": id }, title)))));
  jump.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-target]");
    if (!a) return;
    e.preventDefault();  // the hash is the route, so scroll without changing it
    const target = document.getElementById(a.dataset.target);
    target.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    target.querySelector("h2").focus({ preventScroll: true });
  });

  main.replaceChildren(back, el("div", { class: `detail ${st.css}` },
    el("header", { class: "detail-head" },
      sevTag(i.severity, "large"),
      el("div", { class: "detail-title" },
        el("p", { class: "detail-kicker" },
          el("span", { class: "badge" }, st.label), el("span", {}, whereText(i)), el("span", {}, i.sector), changeFlag(i)),
        el("h1", { tabindex: "-1" }, i.title),
        el("p", { class: "deck" }, i.status_note))),

    el("aside", { class: "glance", "aria-labelledby": "glance-h" },
      el("h2", { id: "glance-h" }, "At a glance"),
      el("dl", {},
        el("dt", {}, "Severity"), el("dd", {}, `${i.severity} of 5 (${(SEVERITY[i.severity] || {}).label || "not rated"}). `,
          sentence(String(i.severity_why || "").replace(/^\d\s+\w+:\s*/, ""))),
        el("dt", {}, "When"), el("dd", {}, i.date_text),
        el("dt", {}, "Where"), el("dd", {}, i.region),
        el("dt", {}, "Last updated"), el("dd", {}, fmtDate(i.last_updated))),
      jump),

    el("div", { class: "article" }, parts.map(([id, title, ...content]) =>
      el("section", { id }, el("h2", { tabindex: "-1" }, title), ...content))),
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

/** The state links are a nice-to-have: if they fail to load, the reporting section simply leaves them out. */
async function loadStateLinks() {
  try {
    const res = await fetch("data/state-reporting.json", { cache: "no-cache" });
    return res.ok ? await res.json() : null;
  } catch (e) {
    return null;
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
  STATE_LINKS = await loadStateLinks();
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
      sevList.append(el("dt", {}, sevTag(level, "mini"), s.label), el("dd", {}, s.crit));
    }
  }
}

// ---------------------------------------------------------------- light and dark theme

/** The header switch. theme.js has already applied the saved choice or the device setting. */
function setupThemeToggle() {
  const root = document.documentElement;
  const button = document.getElementById("theme-toggle");
  const system = window.matchMedia("(prefers-color-scheme: dark)");
  const saved = () => { try { return localStorage.getItem("theme"); } catch (e) { return null; } };
  const apply = (theme) => {
    root.setAttribute("data-theme", theme);
    if (button) button.setAttribute("aria-pressed", String(theme === "dark"));
  };
  apply(root.getAttribute("data-theme") === "dark" ? "dark" : "light");
  if (button) {
    button.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      try { localStorage.setItem("theme", next); } catch (e) { /* storage blocked: the switch still works for this visit */ }
      apply(next);
    });
  }
  // With no saved choice, keep following the device if its setting changes.
  system.addEventListener("change", (e) => { if (!saved()) apply(e.matches ? "dark" : "light"); });
  // Print in light so pages are readable on paper, then restore.
  let before = null;
  window.addEventListener("beforeprint", () => { before = root.getAttribute("data-theme"); root.setAttribute("data-theme", "light"); });
  window.addEventListener("afterprint", () => { if (before) root.setAttribute("data-theme", before); });
}

document.addEventListener("DOMContentLoaded", () => {
  setupThemeToggle();
  if (document.body.dataset.page === "about") fillAboutPage();
  else startBoard();
});
