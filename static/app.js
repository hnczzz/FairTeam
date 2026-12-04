"use strict";

const select = (selector, root = document) => root.querySelector(selector);
const dialog = select("#confirm-dialog");
const confirmButton = select("#confirm-action");
const toast = select("#toast");
let pending = null;

function notify(message) {
  toast.textContent = message;
  toast.hidden = false;
  setTimeout(() => { toast.hidden = true; }, 5500);
}
const savedNotice = sessionStorage.getItem("fairteam-notice");
if (savedNotice) {
  sessionStorage.removeItem("fairteam-notice");
  notify(savedNotice);
}

async function change(url, method, body) {
  const response = await fetch(url, {
    method, headers: {"Content-Type": "application/json", "X-FairTeam-Request": "1"},
    body: JSON.stringify(body)
  });
  if (response.status === 204) return {};
  const result = await response.json();
  if (!response.ok) {
    const error = new Error(result.error || "The request failed. Please try again.");
    error.fields = result.fields || {};
    throw error;
  }
  return result;
}

function navigateAfterSave(message, url) {
  sessionStorage.setItem("fairteam-notice", message);
  if (url) location.assign(url);
  else location.reload();
}

function clearErrors(form) {
  form.querySelectorAll(".field-error,.form-error").forEach(node => { node.textContent = ""; });
  form.querySelectorAll("[aria-invalid]").forEach(node => node.removeAttribute("aria-invalid"));
}

function fieldError(input, message) {
  input.setAttribute("aria-invalid", "true");
  const label = document.getElementById("err-" + input.name);
  if (label) label.textContent = message;
}

document.querySelectorAll("form[data-api]").forEach(form => {
  form.addEventListener("invalid", event => fieldError(event.target, event.target.validationMessage), true);
  form.addEventListener("input", event => {
    const input = event.target;
    input.removeAttribute("aria-invalid");
    const error = document.getElementById("err-" + input.name);
    if (error) error.textContent = "";
  });
  form.addEventListener("submit", async event => {
    event.preventDefault();
    clearErrors(form);
    const button = event.submitter;
    button.disabled = true;
    try {
      const editId = form.dataset.editId;
      const method = editId ? "PUT" : (form.dataset.method || "POST");
      const result = await change(form.dataset.api + (editId ? "/" + editId : ""), method,
                                  Object.fromEntries(new FormData(form)));
      navigateAfterSave(form.dataset.success || "Project created.", form.dataset.newProject ? "/projects/" + result.id + "/team" : null);
    } catch (error) {
      select(".form-error",form).textContent = error.message;
      for (const [name, message] of Object.entries(error.fields || {})) fieldError(form.elements[name], message);
      form.querySelector("[aria-invalid=true]")?.focus();
    } finally {
      button.disabled = false;
    }
  });
});

const editor = select("[data-editor]");
if (editor) {
  const title = select("[data-form-title]");
  const save = select("[data-save]", editor);
  const cancel = select("[data-cancel-edit]", editor);
  const initialTitle = title.textContent, initialSave = save.textContent;
  document.querySelectorAll("[data-edit]").forEach(button => button.addEventListener("click", () => {
    const row = JSON.parse(button.dataset.edit);
    editor.dataset.editId = row.id;
    clearErrors(editor);
    for (const input of editor.elements) {
      if (input.name && Object.hasOwn(row, input.name)) input.value = row[input.name];
    }
    title.textContent = "Edit " + editor.dataset.editor;
    save.textContent = "Save Changes";
    cancel.hidden = false;
    editor.elements.name.focus();
  }));
  cancel.addEventListener("click", () => {
    delete editor.dataset.editId;
    editor.reset();
    clearErrors(editor);
    title.textContent = initialTitle;
    save.textContent = initialSave;
    cancel.hidden = true;
    editor.elements.name.focus();
  });
}

function confirmChange(title, description, label, operation) {
  select("#dialog-title").textContent = title;
  select("#dialog-message").textContent = description;
  select(".form-error", dialog).textContent = "";
  confirmButton.textContent = label;
  pending = operation;
  dialog.showModal();
  select("#cancel-action").focus();
}

select("#cancel-action").addEventListener("click", () => dialog.close());
dialog.addEventListener("close", () => { pending = null; });
dialog.addEventListener("cancel", event => { if (confirmButton.disabled) event.preventDefault(); });
confirmButton.addEventListener("click", async () => {
  if (!pending || confirmButton.disabled) return;
  confirmButton.disabled = true;
  select("#cancel-action").disabled = true;
  try {
    await pending();
    dialog.close();
  } catch (error) {
    select(".form-error", dialog).textContent = error.message;
  } finally {
    confirmButton.disabled = false;
    select("#cancel-action").disabled = false;
  }
});

document.querySelectorAll("[data-action]").forEach(button => button.addEventListener("click", () => {
  const action = button.dataset.action;
  if (action === "keep" || action === "review") {
    const keep = action === "keep";
    select("#kept").hidden = !keep;
    select("#suggestion-content").hidden = keep;
    select(keep ? "[data-action=review]" : "[data-action=apply]").focus();
    if (keep) notify("Current tasks kept.");
  } else if (action === "apply") {
    const move = JSON.parse(button.dataset.move);
    confirmChange("Confirm reassignment", "Move “" + move.task_name + "” from " + move.from_name + " to " + move.to_name + "?", "Confirm Reassignment", async () => {
      await change(button.dataset.url,"POST",{task_id:move.task_id, from_id:move.from_id, to_id:move.to_id, revision:move.revision, confirmed:true});
      navigateAfterSave(move.task_name + " reassigned to " + move.to_name + ".");
    });
  } else if (action === "delete") {
    confirmChange("Delete task?", "Remove “" + button.dataset.name + "” from this project?", "Delete Task", async () => {
      await change(button.dataset.url,"DELETE",{});
      navigateAfterSave("Task deleted.");
    });
  } else if (action === "reset") {
    confirmChange("Reset demo project?", "Restore the original four members and five tasks. This clears edits and transfer history in the demo project.", "Reset Demo", async () => {
      await change("/api/demo/reset","POST",{confirmed:true});
      navigateAfterSave("Demo reset.");
    });
  }
}));

const ownerFilter = select("#filter-owner");
const statusFilter = select("#filter-status");
function filterTasks() {
  let visible = 0;
  document.querySelectorAll(".task-card").forEach(card => {
    card.hidden = Boolean((ownerFilter.value && card.dataset.owner !== ownerFilter.value) ||
                          (statusFilter.value && card.dataset.status !== statusFilter.value));
    if (!card.hidden) visible++;
  });
  select("#empty-tasks").hidden = visible !== 0;
}
ownerFilter?.addEventListener("change", filterTasks);
statusFilter?.addEventListener("change", filterTasks);
