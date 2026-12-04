// app.js — фронтенд: навигация, формы входа/регистрации, вызов /api/auth/* и /api/projects, /api/tasks.
(function () {
    "use strict";

    const $ = (sel) => document.querySelector(sel);

    function setError(el, msg) {
        const box = document.getElementById(el);
        if (box) {
            box.textContent = msg || "";
            box.style.display = msg ? "block" : "none";
        }
    }

    async function postJSON(url, body) {
        const res = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            credentials: "same-origin",
            body: JSON.stringify(body),
        });
        const data = await res.json().catch(() => ({}));
        return { status: res.status, data };
    }

    async function getJSON(url) {
        const res = await fetch(url, { credentials: "same-origin" });
        return { status: res.status, data: await res.json().catch(() => ({})) };
    }

    function initLoginForm() {
        const form = $("#login-form");
        if (!form) return;
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            setError("auth-error", "");
            const fd = new FormData(form);
            const { status, data } = await postJSON("/api/auth/login", {
                username: fd.get("username"),
                password: fd.get("password"),
            });
            if (status === 200) {
                window.location.href = "/";
            } else {
                setError("auth-error", (data && data.error) || "Ошибка входа");
            }
        });
    }

    function initRegisterForm() {
        const form = $("#register-form");
        if (!form) return;
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            setError("auth-error", "");
            const fd = new FormData(form);
            const { status, data } = await postJSON("/api/auth/register", {
                username: fd.get("username"),
                email: fd.get("email"),
                password: fd.get("password"),
            });
            if (status === 201) {
                window.location.href = "/";
            } else {
                setError("auth-error", (data && data.error) || "Ошибка регистрации");
            }
        });
    }

    async function loadDashboard() {
        const me = await getJSON("/api/auth/me");
        const user = me.status === 200 ? me.data : null;

        const container = document.getElementById("dashboard");
        if (!container) return;

        if (!user) {
            container.innerHTML = "<p class='hint'>Войдите, чтобы увидеть задачи.</p>";
            return;
        }

        const projects = await getJSON("/api/projects");
        const tasks = await getJSON("/api/tasks");

        const ownTasks = (tasks.data || []).filter((t) => t.assignee_id === user.id);
        const html = [
            "<h3>Мои задачи</h3>",
            ownTasks.length === 0
                ? "<p class='hint'>Нет назначенных задач.</p>"
                : "<ul class='task-list'>" +
                  ownTasks
                      .map(
                          (t) =>
                              `<li class='task-item status-${t.status}'><strong>${t.title}</strong> <span class='status'>${t.status}</span></li>`
                      )
                      .join("") +
                  "</ul>",
        ].join("");
        container.innerHTML = html;
    }

    document.addEventListener("DOMContentLoaded", () => {
        initLoginForm();
        initRegisterForm();
        loadDashboard();
        console.log("CRM: frontend module loaded.");
    });
})();
