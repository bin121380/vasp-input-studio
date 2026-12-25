const samples = JSON.parse(document.getElementById("samples").textContent);
const nav = document.querySelector("nav");
const tier = document.getElementById("tier");
const picker = document.querySelector("[data-file]");
const language = document.getElementById("language");
const share = document.getElementById("share");
const names = {SrTiO3: "立方钙钛矿", Si: "金刚石结构原胞", MoS2: "六方单层"};
const tiers = {Initial: "初始", Quick: "快速", Standard: "标准", High: "高精度"};
const localized = Array.from(document.querySelectorAll("[data-zh]"), (el) => [el, el.textContent]);
const aria = Array.from(document.querySelectorAll("[data-zh-aria]"), (el) => [el, el.getAttribute("aria-label")]);
let active, chinese, shareTimer;
const render = StudioInspector.attach(document.getElementById("input-inspector"), {
  getZip: (sample) => new Blob([Uint8Array.from(atob(sample.zip), (char) => char.charCodeAt(0))], {type: "application/zip"}),
  onFileChange: updateAddress,
});

function localize(zh) {
  if (zh === chinese) return;
  chinese = zh;
  document.documentElement.lang = zh ? "zh-CN" : "en";
  language.lang = zh ? "en" : "zh-CN";
  for (const [el, en] of localized) el.textContent = zh ? el.dataset.zh : en;
  for (const [el, en] of aria) {
    const value = zh ? el.dataset.zhAria : en;
    el.setAttribute("aria-label", value);
    if (el.hasAttribute("title")) el.title = value;
  }
  tier.replaceChildren(...samples[0].versions.map(({label}) =>
    new Option(zh ? tiers[label] + " · " + label : label, label)));
}
function compare(file) {
  const version = active.versions[tier.selectedIndex];
  document.getElementById("metrics").textContent =
    "SCF " + version.mesh.split(" ").join(" × ") + " · ENCUT " + version.cutoff + " eV";
  render({...active, input_review: {entries: version.entries}, zip: version.zip,
    downloadName: active.name + "-" + version.label.toLowerCase()}, file);
}

// Links contain only built-in sample IDs, tier labels and file names.
// Keep the Back button useful by replacing changes within an example.
function address(sample = active.name, zh = chinese) {
  return "#" + (zh ? "zh/" : "") + [sample, tier.value, picker.value].join("/");
}
function updateAddress() {
  if (!share.hidden) history.replaceState(null, "", address());
}
function fromHash() {
  const parts = location.hash.slice(1).split("/");
  localize(parts[0] === "zh");
  if (chinese) parts.shift();
  const [name, label, file] = parts;
  active = samples.find((sample) => sample.name === name) || samples[0];
  tier.value = active.versions.find((version) => version.label === label)?.label || "Initial";
  const count = active.structure.atoms.length;
  const layer = active.material_settings.material_class === "2d";
  const heading = active.label + " · " + (chinese ? names[active.name] : active.description);
  document.title = heading + " | VASP Input Studio";
  document.getElementById("name").textContent = heading;
  document.getElementById("description").textContent = chinese
    ? "每个晶胞 " + count + " 个原子 · PBE · " + (layer ? "面内能带路径" : "块体晶体")
    : count + " atoms per cell · PBE · " + (layer ? "In-plane band path" : "Bulk crystal");
  for (const button of nav.children) button.setAttribute("aria-pressed", String(button.value === active.name));
  compare(file || "INCAR.scf");
}

for (const sample of samples) {
  const button = document.createElement("button");
  button.textContent = sample.label;
  button.value = sample.name;
  button.addEventListener("click", () => { location.hash = address(sample.name); });
  nav.append(button);
}
tier.addEventListener("change", () => { compare(); updateAddress(); });
language.addEventListener("click", () => { location.hash = address(active.name, !chinese); });
share.hidden = !["http:", "https:"].includes(location.protocol);
share.addEventListener("click", async () => {
  updateAddress();
  clearTimeout(shareTimer);
  try {
    await navigator.clipboard.writeText(location.origin + location.pathname + address());
    share.textContent = chinese ? "链接已复制" : "Link copied";
  } catch {
    share.textContent = chinese ? "请复制地址栏链接" : "Copy from address bar";
  }
  shareTimer = setTimeout(() => { share.textContent = chinese ? "复制链接" : "Copy link"; }, 2200);
});
window.addEventListener("hashchange", fromHash);
fromHash();
