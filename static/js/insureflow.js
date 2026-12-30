/* InsureFlow Enterprise Interactive Controls */
document.addEventListener("DOMContentLoaded", function () {
    const htmlEl = document.documentElement;
    const themeToggle = document.getElementById("themeToggle");
    const themeIcon = document.getElementById("themeIcon");
    const sidebarToggle = document.getElementById("sidebarToggle");
    const wrapper = document.getElementById("wrapper");

    // Theme persistence
    const savedTheme = localStorage.getItem("insureflow-theme");
    if (savedTheme === "dark" || savedTheme === "light") {
        htmlEl.setAttribute("data-bs-theme", savedTheme);
    }

    function updateThemeIcon() {
        if (!themeIcon) return;
        const isDark = htmlEl.getAttribute("data-bs-theme") === "dark";
        themeIcon.className = isDark ? "bi bi-sun" : "bi bi-moon-stars";
    }
    updateThemeIcon();

    if (themeToggle) {
        themeToggle.addEventListener("click", function () {
            const current = htmlEl.getAttribute("data-bs-theme") || "light";
            const next = current === "dark" ? "light" : "dark";
            htmlEl.setAttribute("data-bs-theme", next);
            localStorage.setItem("insureflow-theme", next);
            updateThemeIcon();
        });
    }

    if (sidebarToggle && wrapper) {
        sidebarToggle.addEventListener("click", function (e) {
            e.preventDefault();
            wrapper.classList.toggle("toggled");
        });
    }

    // Highlight active sidebar link
    const currentPath = window.location.pathname;
    document.querySelectorAll(".sidebar-wrapper .list-group-item").forEach(function (link) {
        const href = link.getAttribute("href");
        if (href && href !== "/" && currentPath.startsWith(href)) {
            link.classList.add("active-nav");
        }
    });
});
