const elements = {
  serviceStatus: document.querySelector("#service-status"),
  authForm: document.querySelector("#auth-form"),
  authEmail: document.querySelector("#auth-email"),
  authPassword: document.querySelector("#auth-password"),
  registerButton: document.querySelector("#register-button"),
  authStatus: document.querySelector("#auth-status"),
  workspaceForm: document.querySelector("#workspace-form"),
  workspaceName: document.querySelector("#workspace-name"),
  workspaceList: document.querySelector("#workspace-list"),
  uploadForm: document.querySelector("#upload-form"),
  uploadButton: document.querySelector("#upload-button"),
  documentFile: document.querySelector("#document-file"),
  uploadStatus: document.querySelector("#upload-status"),
  documentList: document.querySelector("#document-list"),
  questionForm: document.querySelector("#question-form"),
  questionInput: document.querySelector("#question-input"),
  askButton: document.querySelector("#ask-button"),
  answerState: document.querySelector("#answer-state"),
  answerText: document.querySelector("#answer-text"),
  citationList: document.querySelector("#citation-list"),
  evidenceTitle: document.querySelector("#evidence-title"),
  evidenceMeta: document.querySelector("#evidence-meta"),
  evidenceText: document.querySelector("#evidence-text"),
};

const state = {
  labels: {},
  token: sessionStorage.getItem("xunwen.token") || "",
  workspaceId: "",
};

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text) {
    element.textContent = text;
  }
  if (className) {
    element.className = className;
  }
  return element;
}

function label(key, fallback = "") {
  return state.labels[key] || fallback;
}

function applyTranslations() {
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    element.textContent = label(element.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((element) => {
    element.placeholder = label(element.dataset.i18nPlaceholder);
  });
}

async function parseError(response) {
  try {
    const body = await response.json();
    return body.error?.message || body.detail || `HTTP ${response.status}`;
  } catch {
    return `HTTP ${response.status}`;
  }
}

async function api(path, options = {}) {
  const headers = new Headers(options.headers || {});
  if (state.token) {
    headers.set("Authorization", `Bearer ${state.token}`);
  }
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  const response = await fetch(path, {...options, headers});
  if (!response.ok) {
    throw new Error(await parseError(response));
  }
  return response.json();
}

function setAuthenticated(token) {
  state.token = token;
  sessionStorage.setItem("xunwen.token", token);
  elements.authStatus.textContent = label("authenticated");
}

async function authenticate(path) {
  const body = {
    email: elements.authEmail.value,
    password: elements.authPassword.value,
  };
  const response = await api(path, {
    method: "POST",
    body: JSON.stringify(body),
  });
  setAuthenticated(response.token);
  await loadWorkspaces();
}

async function loadWorkspaces() {
  if (!state.token) {
    return;
  }
  try {
    const workspaces = await api("/api/workspaces");
    elements.workspaceList.replaceChildren();
    if (workspaces.length === 0) {
      elements.workspaceList.append(node("p", label("noWorkspaces"), "muted"));
      return;
    }
    for (const workspace of workspaces) {
      const button = node("button", workspace.name, "list-button");
      button.type = "button";
      if (workspace.id === state.workspaceId) {
        button.classList.add("active");
      }
      button.addEventListener("click", () => selectWorkspace(workspace.id));
      elements.workspaceList.append(button);
    }
    if (!state.workspaceId) {
      await selectWorkspace(workspaces[0].id);
    }
  } catch (error) {
    elements.authStatus.textContent = error.message;
  }
}

async function selectWorkspace(workspaceId) {
  state.workspaceId = workspaceId;
  await loadWorkspaces();
  await loadDocuments();
}

async function createWorkspace() {
  if (!state.token) {
    elements.authStatus.textContent = label("authRequired");
    return;
  }
  const workspace = await api("/api/workspaces", {
    method: "POST",
    body: JSON.stringify({name: elements.workspaceName.value}),
  });
  elements.workspaceForm.reset();
  state.workspaceId = workspace.id;
  await loadWorkspaces();
  await loadDocuments();
}

async function loadDocuments() {
  elements.documentList.replaceChildren();
  if (!state.workspaceId) {
    return;
  }
  const documents = await api(
    `/api/workspaces/${state.workspaceId}/documents`,
  );
  if (documents.length === 0) {
    elements.documentList.append(node("p", label("noDocuments"), "muted"));
    return;
  }
  for (const document of documents) {
    const row = node("div", "", "document-row");
    row.append(
      node("span", document.filename),
      node("small", `${document.status} · ${document.page_count}p`, "muted"),
    );
    elements.documentList.append(row);
  }
}

async function waitForJob(jobId) {
  for (let attempt = 0; attempt < 120; attempt += 1) {
    const job = await api(`/api/jobs/${jobId}`);
    if (job.status === "ready" || job.status === "failed") {
      return job;
    }
    await new Promise((resolve) => window.setTimeout(resolve, 500));
  }
  throw new Error(label("jobTimeout"));
}

async function uploadDocument() {
  if (!state.workspaceId) {
    elements.uploadStatus.textContent = label("workspaceRequired");
    return;
  }
  const file = elements.documentFile.files[0];
  if (!file) {
    return;
  }
  const form = new FormData();
  form.append("file", file);
  elements.uploadButton.disabled = true;
  elements.uploadStatus.textContent = label("uploading");
  try {
    const uploaded = await api(
      `/api/workspaces/${state.workspaceId}/documents`,
      {method: "POST", body: form},
    );
    const job = await waitForJob(uploaded.job_id);
    elements.uploadStatus.textContent = job.err || job.status;
    await loadDocuments();
  } catch (error) {
    elements.uploadStatus.textContent = error.message;
  } finally {
    elements.uploadButton.disabled = false;
  }
}

function renderState(value) {
  elements.answerState.className = `state-badge state-${value}`;
  elements.answerState.textContent =
    value === "kb" ? label("stateKb") : label("stateNone");
}

async function askQuestion(event) {
  event.preventDefault();
  if (!state.workspaceId) {
    elements.answerText.textContent = label("workspaceRequired");
    return;
  }
  elements.askButton.disabled = true;
  elements.citationList.replaceChildren();
  try {
    const evidence = await api(
      `/api/workspaces/${state.workspaceId}/evidence`,
      {
        method: "POST",
        body: JSON.stringify({
          question: elements.questionInput.value,
          top_k: 8,
        }),
      },
    );
    renderState(evidence.state);
    elements.answerText.textContent =
      evidence.state === "kb"
        ? label("answerKbFallback")
        : label("answerNone");
    for (const citation of evidence.citations) {
      const button = node(
        "button",
        `[${citation.n}] ${citation.doc} p${citation.page}`,
        "citation-chip",
      );
      button.type = "button";
      button.addEventListener("click", () => showChunk(citation));
      elements.citationList.append(button);
    }
  } catch (error) {
    elements.answerState.className = "state-badge state-none";
    elements.answerText.textContent = error.message;
  } finally {
    elements.askButton.disabled = false;
  }
}

async function showChunk(citation) {
  try {
    const chunk = await api(`/api/chunks/${citation.chunk_id}`);
    elements.evidenceTitle.textContent = chunk.doc;
    elements.evidenceMeta.textContent = [
      `${label("pageLabel")} ${chunk.page}`,
      chunk.section || label("sectionEmpty"),
      `${chunk.char_start}–${chunk.char_end}`,
    ].join(" · ");
    elements.evidenceText.textContent = chunk.text;
  } catch (error) {
    elements.evidenceText.textContent = error.message;
  }
}

async function initialise() {
  const response = await fetch("/i18n/zh.json");
  state.labels = await response.json();
  applyTranslations();
  const health = await fetch("/health").then((item) => item.json());
  elements.serviceStatus.textContent =
    `${label("serviceReady")} ${health.version}`;
  if (state.token) {
    elements.authStatus.textContent = label("authenticated");
    await loadWorkspaces();
  }
}

elements.authForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await authenticate("/api/auth/login");
  } catch (error) {
    elements.authStatus.textContent = error.message;
  }
});
elements.registerButton.addEventListener("click", async () => {
  try {
    await authenticate("/api/auth/register");
  } catch (error) {
    elements.authStatus.textContent = error.message;
  }
});
elements.workspaceForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    await createWorkspace();
  } catch (error) {
    elements.authStatus.textContent = error.message;
  }
});
elements.uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  await uploadDocument();
});
elements.questionForm.addEventListener("submit", askQuestion);

initialise().catch((error) => {
  elements.serviceStatus.textContent = error.message;
});
