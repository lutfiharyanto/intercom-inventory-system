(function () {
  "use strict";

  // ---------------------------------------------------------- mobile sidebar
  var sidebar = document.getElementById("sidebar");
  var overlay = document.getElementById("sidebar-overlay");
  var toggle = document.getElementById("sidebar-toggle");

  function closeSidebar() {
    if (!sidebar) return;
    sidebar.classList.remove("open");
    if (overlay) overlay.hidden = true;
    if (toggle) toggle.setAttribute("aria-expanded", "false");
  }

  if (toggle && sidebar) {
    toggle.addEventListener("click", function () {
      var isOpen = sidebar.classList.toggle("open");
      if (overlay) overlay.hidden = !isOpen;
      toggle.setAttribute("aria-expanded", String(isOpen));
    });
  }

  if (overlay) {
    overlay.addEventListener("click", closeSidebar);
  }

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") closeSidebar();
  });

  // --------------------------------------------------------------- dismissals
  document.querySelectorAll("[data-dismiss-alert]").forEach(function (button) {
    button.addEventListener("click", function () {
      var alert = button.closest(".alert");
      if (alert) alert.remove();
    });
  });

  document.querySelectorAll(".flash-list .alert").forEach(function (alert) {
    window.setTimeout(function () {
      alert.style.opacity = "0";
      window.setTimeout(function () {
        alert.remove();
      }, 300);
    }, 5000);
  });

  // ------------------------------------------------------------ delete dialog
  var dialog = document.getElementById("confirm-dialog");
  var form = document.getElementById("confirm-form");
  var title = document.getElementById("confirm-title");
  var message = document.getElementById("confirm-message");

  document.querySelectorAll("[data-delete-url]").forEach(function (button) {
    button.addEventListener("click", function () {
      var target = button.getAttribute("data-delete-url");
      if (!target) return;

      if (!dialog || typeof dialog.showModal !== "function") {
        if (window.confirm(button.getAttribute("data-delete-message") || "Delete this record?")) {
          if (form) {
            form.action = target;
            form.submit();
          }
        }
        return;
      }

      if (form) form.action = target;
      if (title) title.textContent = button.getAttribute("data-delete-title") || "Delete record?";
      if (message) {
        message.textContent =
          button.getAttribute("data-delete-message") || "This action cannot be undone.";
      }
      dialog.showModal();
    });
  });

  if (dialog) {
    document.querySelectorAll("[data-close-dialog]").forEach(function (button) {
      button.addEventListener("click", function () {
        dialog.close();
      });
    });

    dialog.addEventListener("click", function (event) {
      if (event.target === dialog) dialog.close();
    });
  }

  // -------------------------------------------------------- form submit state
  document.querySelectorAll("form[data-loading-text]").forEach(function (formElement) {
    formElement.addEventListener("submit", function () {
      var submitButton = formElement.querySelector('button[type="submit"]');
      if (!submitButton) return;
      submitButton.disabled = true;
      submitButton.textContent = formElement.getAttribute("data-loading-text") || "Saving...";
    });
  });
})();
