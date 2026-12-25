/* Shared by the local workbench and the downloadable, self-contained tour. */
(() => {
  function download(blob, filename) {
    const link = document.createElement("a");
    const url = URL.createObjectURL(blob);
    link.href = url;
    link.download = filename;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  }

  function showCode(pre, text) {
    const lines = text.trimEnd().split("\n");
    pre.replaceChildren();
    // Keep the preview lightweight for supercells. Copy and Save use the full source.
    for (const line of lines.slice(0, 400)) {
      const row = document.createElement("span");
      row.className = "source-line";
      const assignment = line.match(/^(\s*[\w.-]+\s*)(=.*)$/);
      if (assignment) {
        const key = document.createElement("b");
        key.textContent = assignment[1];
        row.append(key, assignment[2]);
      } else {
        row.textContent = line || " ";
      }
      pre.append(row);
    }
    if (lines.length > 400) pre.append("Preview limited to 400 lines. Save the file to see all lines.");
    pre.scrollTop = 0;
    pre.scrollLeft = 0;
  }

  function attach(root, {getZip, onSetup, onFileChange}) {
    const label = (english, chinese) => document.documentElement.lang === "zh-CN" ? chinese : english;
    const find = (selector) => root.querySelector(selector);
    const renderCell = StudioCrystal.attach(find(".crystal-pane"));
    const picker = find("[data-file]");
    const shortcuts = root.querySelectorAll("[data-pick]");
    const pre = find("[data-source]");
    const copy = find("[data-copy]");
    const save = find("[data-save]");
    const status = find("[data-file-state]");
    const downloadButton = find("[data-download]");
    const note = find("[data-bundle-note]");
    const title = find("[data-bundle-title]");
    let active, current, busy, files = [];
    const renderFile = () => {
      current = files.find((item) => item.path === picker.value);
      for (const button of shortcuts) {
        button.setAttribute("aria-pressed", button.dataset.pick === current?.path ? "true" : "false");
        button.disabled = !files.some((item) => item.path === button.dataset.pick);
      }
      showCode(pre, current?.content || "");
      copy.disabled = save.disabled = !current;
      copy.textContent = label("Copy", "复制");
      const tags = current?.generation_state?.tags || [];
      const flags = tags.filter((tag) => ["stale", "manual", "untracked"].includes(tag));
      status.textContent = flags.length ? flags.join(" · ") : (current?.content.trimEnd().split("\n").length || 0) + label(" lines", " 行");
      status.classList.toggle("needs-review", flags.length > 0);
      status.title = current?.generation_state?.note || "";
    };
    const selectFile = () => {
      renderFile();
      onFileChange?.(picker.value);
    };
    picker.addEventListener("change", selectFile);
    for (const button of shortcuts) {
      button.addEventListener("click", () => {
        picker.value = button.dataset.pick;
        selectFile();
      });
    }
    copy.addEventListener("click", async () => {
      if (!current) return;
      try {
        await navigator.clipboard.writeText(current.content);
        copy.textContent = label("Copied", "已复制");
      } catch {
        // Clipboard access can be disabled for local files. Copy all lines even
        // when only the first 400 are displayed.
        const field = document.createElement("textarea");
        field.value = current.content;
        field.style.position = "fixed";
        field.style.opacity = "0";
        document.body.append(field);
        field.select();
        try {
          copy.textContent = document.execCommand("copy") ? label("Copied", "已复制") : label("Use Save file", "请用保存文件");
        } catch {
          copy.textContent = label("Use Save file", "请用保存文件");
        }
        field.remove();
        copy.focus({preventScroll: true});
      }
      setTimeout(() => { copy.textContent = label("Copy", "复制"); }, 1800);
    });
    save.addEventListener("click", () => {
      if (current) download(new Blob([current.content], {type: "text/plain;charset=utf-8"}), current.path);
    });
    find("[data-setup]")?.addEventListener("click", onSetup);
    downloadButton.addEventListener("click", async () => {
      if (!active || busy) return;
      const target = active;
      busy = downloadButton.disabled = true;
      try {
        const archive = await getZip(target);
        if (target === active) download(archive, (target.downloadName || target.name) + "-inputs.zip");
      } catch (error) {
        if (target === active) note.textContent = label("Export failed. ", "导出失败。") + error.message;
      } finally {
        busy = false;
        downloadButton.disabled = !active || !files.length;
      }
    });
    return (detail, preferredFile) => {
      const previous = active?.name === detail?.name ? picker.value : "";
      active = detail;
      files = (detail?.input_review?.entries || []).filter((item) => item.path !== "BORN");
      renderCell(detail?.structure, detail?.name, detail?.material_settings?.material_class === "2d");
      picker.replaceChildren(...files.map((file) => new Option(file.path, file.path)));
      picker.value = [preferredFile, previous, "INCAR.scf", files[0]?.path].find((value) => files.some((file) => file.path === value)) || "";
      picker.disabled = !files.length;
      renderFile();
      const flagged = files.filter((item) => {
        const state = item.generation_state;
        return state?.managed && !state.fresh;
      });
      title.textContent = files.length + label(" saved inputs + manifest.json", " 份输入文件和 manifest.json 清单");
      note.textContent = (flagged.length ? flagged.length + " to review. " : "") +
        label("Original POSCAR and stage files. POTCAR and run data excluded.",
          "含原始 POSCAR 和各阶段输入文件。未包含 POTCAR 和计算结果。");
      note.classList.toggle("needs-review", flagged.length > 0);
      downloadButton.disabled = busy || !files.length;
    };
  }
  window.StudioInspector = {attach};
})();
