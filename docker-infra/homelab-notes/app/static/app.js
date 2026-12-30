const notesElement = document.getElementById("notes");
const saveStatus = document.getElementById("save-status");
const taskForm = document.getElementById("task-form");
const taskInput = document.getElementById("task-input");
const taskList = document.getElementById("task-list");
const taskCount = document.getElementById("task-count");
const emptyState = document.getElementById("empty-state");
const errorMessage = document.getElementById("error-message");

let saveTimer = null;
let saveVersion = 0;

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.add("visible");
}

function clearError() {
    errorMessage.textContent = "";
    errorMessage.classList.remove("visible");
}

async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    if (!response.ok) {
        throw new Error(`Request failed (${response.status})`);
    }

    return response.json();
}

async function loadState() {
    try {
        const state = await apiRequest("/api/state");

        notesElement.value = state.notes;
        notesElement.disabled = false;
        saveStatus.textContent = "All changes saved";
        saveStatus.className = "status saved";

        renderTasks(state.tasks);
        clearError();
    } catch (error) {
        notesElement.placeholder = "Unable to load notes.";
        saveStatus.textContent = "Connection error";
        saveStatus.className = "status error";
        showError("Unable to connect to the notes service. Please refresh the page.");
        console.error(error);
    }
}

function scheduleNoteSave() {
    clearTimeout(saveTimer);

    const version = ++saveVersion;
    saveStatus.textContent = "Unsaved changes";
    saveStatus.className = "status";

    saveTimer = setTimeout(() => saveNotes(version), 700);
}

async function saveNotes(version) {
    saveStatus.textContent = "Saving...";

    try {
        await apiRequest("/api/notes", {
            method: "PUT",
            body: JSON.stringify({
                content: notesElement.value
            })
        });

        if (version === saveVersion) {
            saveStatus.textContent = "All changes saved";
            saveStatus.className = "status saved";
            clearError();
        }
    } catch (error) {
        if (version === saveVersion) {
            saveStatus.textContent = "Save failed";
            saveStatus.className = "status error";
            showError("Unable to save your notes. Your changes may not be stored.");
        }
        console.error(error);
    }
}

function renderTasks(tasks) {
    taskList.replaceChildren();

    const completedCount = tasks.filter(task => task.completed).length;
    taskCount.textContent = `${tasks.length} tasks · ${completedCount} completed`;
    emptyState.style.display = tasks.length ? "none" : "block";

    for (const task of tasks) {
        const item = document.createElement("li");
        item.className = `task-item${task.completed ? " completed" : ""}`;

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.className = "task-checkbox";
        checkbox.checked = task.completed;
        checkbox.setAttribute("aria-label", "Mark task complete");

        checkbox.addEventListener("change", async () => {
            checkbox.disabled = true;

            try {
                await apiRequest(`/api/tasks/${task.id}`, {
                    method: "PATCH",
                    body: JSON.stringify({
                        completed: checkbox.checked
                    })
                });

                await refreshTasks();
                clearError();
            } catch (error) {
                checkbox.checked = task.completed;
                checkbox.disabled = false;
                showError("Unable to update task.");
                console.error(error);
            }
        });

        const title = document.createElement("span");
        title.className = "task-title";
        title.textContent = task.title;

        const deleteButton = document.createElement("button");
        deleteButton.type = "button";
        deleteButton.className = "delete-button";
        deleteButton.textContent = "×";
        deleteButton.setAttribute("aria-label", "Delete task");

        deleteButton.addEventListener("click", async () => {
            deleteButton.disabled = true;

            try {
                await apiRequest(`/api/tasks/${task.id}`, {
                    method: "DELETE"
                });

                await refreshTasks();
                clearError();
            } catch (error) {
                deleteButton.disabled = false;
                showError("Unable to delete task.");
                console.error(error);
            }
        });

        item.append(checkbox, title, deleteButton);
        taskList.appendChild(item);
    }
}

async function refreshTasks() {
    const state = await apiRequest("/api/state");
    renderTasks(state.tasks);
}

taskForm.addEventListener("submit", async event => {
    event.preventDefault();

    const title = taskInput.value.trim();

    if (!title) return;

    taskInput.disabled = true;

    try {
        await apiRequest("/api/tasks", {
            method: "POST",
            body: JSON.stringify({ title })
        });

        taskInput.value = "";
        await refreshTasks();
        clearError();
    } catch (error) {
        showError("Unable to add task.");
        console.error(error);
    } finally {
        taskInput.disabled = false;
        taskInput.focus();
    }
});

notesElement.addEventListener("input", scheduleNoteSave);

loadState();