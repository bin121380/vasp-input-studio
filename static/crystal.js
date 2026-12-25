/* A small orthographic viewer for POSCAR cells. No network, WebGL or build step. */
(() => {
  const colors = {
    Sr: "#19a999", Ti: "#4161d3", O: "#ef5851", Si: "#3976df", Mo: "#168f91", S: "#eaa72e",
    H: "#a0b5d2", C: "#475971", N: "#455bd1", Fe: "#cf673b", Na: "#8358ce", Cl: "#54a957",
    Mn: "#965cb8", Co: "#3394ce", Mg: "#3d9c58", Al: "#75899e", Ba: "#198267", Li: "#9956cf",
  };
  const fallback = ["#087e8b", "#d96c42", "#9167cf", "#177dc7", "#bf5585", "#63872e", "#5765bd"];
  const color = (element) => colors[element] || fallback[Array.from(element).reduce((n, c) => n + c.charCodeAt(0), 0) % fallback.length];
  const radii = { Sr: .47, Ti: .39, O: .30, Si: .45, S: .45, Mo: .58, H: .18, C: .30 };
  const add = (a, b) => a.map((x, i) => x + b[i]);
  const scale = (a, f) => a.map((x) => x * f);
  const toCart = (lattice, f) => lattice.reduce((v, a, i) => add(v, scale(a, f[i])), [0, 0, 0]);
  const edges = [[0,1],[0,2],[0,4],[1,3],[1,5],[2,3],[2,6],[3,7],[4,5],[4,6],[5,7],[6,7]];

  function buildScene(structure, mode) {
    const repeats = mode === "layer" ? [3, 3, 1] : mode === "repeat" ? [2, 2, 2] : [1, 1, 1];
    const lattice = structure.lattice;
    const center = toCart(lattice, scale(repeats, -.5));
    const corners = Array.from({length: 8}, (_, n) =>
      add(center, toCart(lattice, repeats.map((r, i) => (n >> i) & 1 ? r : 0))));
    const spheres = [];
    for (const atom of structure.atoms) {
      // Periodic copies are display-only. Never alter the POSCAR or site count.
      const offsets = repeats.map((count, i) => {
        const values = Array.from({length: count}, (_, j) => j);
        if (mode === "boundary" && atom.fractional) {
          if (Math.abs(atom.fractional[i]) < 1e-6) values.push(1);
          if (Math.abs(atom.fractional[i] - 1) < 1e-6) values.push(-1);
        }
        return values;
      });
      for (const x of offsets[0]) for (const y of offsets[1]) for (const z of offsets[2]) {
        const position = add(add(center, atom.cartesian), toCart(lattice, [x, y, z]));
        spheres.push({position, color: color(atom.element), radius: radii[atom.element] || .36});
      }
    }
    return {corners, spheres, lattice};
  }

  function rotation(yaw, pitch) {
    const c = Math.cos(yaw), s = Math.sin(yaw), u = Math.cos(pitch), v = Math.sin(pitch);
    return ([x, y, z]) => {
      const d = y * c - x * s;
      return [x * c + y * s, -z * u - d * v, z * v - d * u];
    };
  }

  function draw(canvas, scene, camera, thumbnail = false) {
    const {clientWidth: width, clientHeight: height} = canvas;
    if (!width || !height) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 2.5);
    const w = Math.round(width * ratio), h = Math.round(height * ratio);
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, width, height);
    if (!scene) return;
    const rotate = rotation(camera.yaw, camera.pitch);
    const corners = scene.corners.map(rotate);
    const spheres = scene.spheres.map((atom) => ({...atom, xyz: rotate(atom.position)}));
    let halfX = .1, halfY = .1;
    const fit = ([x,y], r) => {
      halfX = Math.max(halfX, Math.abs(x) + r);
      halfY = Math.max(halfY, Math.abs(y) + r);
    };
    corners.forEach((point) => fit(point, 0));
    spheres.forEach(({xyz, radius}) => fit(xyz, radius));
    const factor = Math.min(width / halfX, height / halfY) * .435 * camera.zoom;
    const project = ([x, y]) => [width / 2 + x * factor, height / 2 + y * factor];
    const line = (a, b, stroke, weight) => {
      ctx.beginPath();
      ctx.moveTo(...a);
      ctx.lineTo(...b);
      ctx.lineWidth = weight;
      ctx.strokeStyle = stroke;
      ctx.stroke();
    };
    for (const [i, j] of edges) {
      const back = corners[i][2] + corners[j][2] < 0;
      line(project(corners[i]), project(corners[j]), back ? "#afc1d6" : "#7d98b9", thumbnail ? 1.1 : 1.65);
    }
    spheres.sort((a, b) => a.xyz[2] - b.xyz[2]);
    for (const atom of spheres) {
      const [x, y] = project(atom.xyz);
      const r = Math.max(1.5, factor * atom.radius);
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = atom.color;
      ctx.fill();
      if (r > 3 && spheres.length < 2500) {
        const light = ctx.createRadialGradient(x - r * .33, y - r * .4, 0, x - r * .17, y - r * .22, r * 1.3);
        light.addColorStop(0, "#ffffffbf");
        light.addColorStop(.32, "#ffffff18");
        light.addColorStop(.56, "#16223e08");
        light.addColorStop(.82, "#10214d62");
        light.addColorStop(1, "#10214d28");
        ctx.fillStyle = light;
        ctx.fill();
      }
    }
    if (!thumbnail) {
      const origin = [45, height - 42];
      ctx.font = "bold 11px system-ui";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      scene.lattice.forEach((vector, i) => {
        const [x, y] = rotate(scale(vector, 1 / Math.hypot(...vector)));
        const stroke = ["#b63e43", "#03796c", "#2856bd"][i];
        line(origin, add(origin, [x * 24, y * 24]), stroke, 2);
        ctx.fillStyle = stroke;
        ctx.fillText("abc"[i], ...add(origin, [x * 33, y * 33]));
      });
    }
  }

  const initialCamera = (layer) => ({yaw: layer ? -.35 : .34, pitch: layer ? 1.46 : .27, zoom: 1});

  function attach(root) {
    const canvas = root.querySelector("canvas");
    const mode = root.querySelector("[data-images]");
    const legend = root.querySelector("[data-legend]");
    let camera = initialCamera(false), structure, scene, drag, frame, project;
    function repaint() {
      if (frame) return;
      frame = requestAnimationFrame(() => {
        frame = null;
        draw(canvas, scene, camera);
      });
    }
    function reset() {
      camera = initialCamera(mode.value === "layer");
      repaint();
    }
    function rebuild() {
      scene = structure && buildScene(structure, mode.value);
      reset();
    }
    function zoom(factor) {
      camera.zoom = Math.max(.35, Math.min(5, camera.zoom * factor));
      repaint();
    }
    function move(dx, dy) {
      camera.yaw += dx;
      camera.pitch += dy;
      repaint();
    }
    mode.addEventListener("change", rebuild);
    root.querySelector("[data-reset]").addEventListener("click", reset);
    root.querySelector("[data-zoom-in]").addEventListener("click", () => zoom(1.2));
    root.querySelector("[data-zoom-out]").addEventListener("click", () => zoom(1 / 1.2));
    canvas.addEventListener("pointerdown", (event) => {
      if (event.button !== 0 || !event.isPrimary) return;
      drag = event;
      canvas.setPointerCapture(event.pointerId);
    });
    canvas.addEventListener("lostpointercapture", () => { drag = null; });
    canvas.addEventListener("pointermove", (event) => {
      if (!drag || drag.pointerId !== event.pointerId) return;
      move((event.clientX - drag.clientX) * .012, (event.clientY - drag.clientY) * .012);
      drag = event;
    });
    canvas.addEventListener("wheel", (event) => {
      if (event.ctrlKey || event.metaKey) return;
      event.preventDefault();
      zoom(event.deltaY < 0 ? 1.08 : 1 / 1.08);
    }, {passive: false});
    canvas.addEventListener("keydown", (event) => {
      const actions = {
        ArrowLeft: () => move(-.12, 0), ArrowRight: () => move(.12, 0),
        ArrowUp: () => move(0, -.12), ArrowDown: () => move(0, .12),
        "+": () => zoom(1.1), "=": () => zoom(1.1), "-": () => zoom(1 / 1.1), Home: reset,
      };
      if (!Object.hasOwn(actions, event.key) || event.ctrlKey || event.metaKey || event.altKey) return;
      event.preventDefault();
      actions[event.key]();
    });
    new ResizeObserver(repaint).observe(canvas);
    return (next, name, layer) => {
      structure = next;
      const n = structure?.atoms?.length || 0;
      for (const option of mode.options) option.disabled = option.value !== "single" && n > 500;
      const switched = project !== name;
      if (switched || mode.selectedOptions[0].disabled) {
        mode.value = n > 500 ? "single" : layer ? "layer" : "boundary";
      }
      project = name;
      legend.replaceChildren();
      const counts = new Map();
      for (const {element} of structure?.atoms || []) counts.set(element, (counts.get(element) || 0) + 1);
      for (const [element, count] of counts) {
        const item = document.createElement("span");
        item.style.setProperty("--atom", color(element));
        item.textContent = element + " × " + count;
        legend.append(item);
      }
      canvas.setAttribute("aria-label", document.documentElement.lang === "zh-CN"
        ? (name || "晶体结构") + "，" + n + " 个原子位点。方向键旋转，加减键缩放，Home 键复位。"
        : (name || "Structure") + ", " + n + " sites. Use arrow keys to rotate, plus or minus to zoom and Home to reset.");
      scene = structure && buildScene(structure, mode.value);
      if (switched) reset();
      else repaint();
    };
  }

  function thumbnail(canvas, structure, layer) {
    const scene = buildScene(structure, layer ? "layer" : "boundary");
    const paint = () => draw(canvas, scene, initialCamera(layer), true);
    new ResizeObserver(paint).observe(canvas);
    paint();
  }

  window.StudioCrystal = {attach, thumbnail};
})();
