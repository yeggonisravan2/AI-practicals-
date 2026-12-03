// MediCare Hospital Booking App - Client Interactions

document.addEventListener("DOMContentLoaded", () => {
    // Auto-dismiss floating flash toast alerts after 6 seconds
    const alerts = document.querySelectorAll(".flash-alert");
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = "0";
            alert.style.transform = "translateY(-10px)";
            setTimeout(() => alert.remove(), 300);
        }, 6000);
    });

    // Global keyboard shortcuts: Esc to close open modals
    window.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
            const openModals = document.querySelectorAll("#change-doctor-modal:not(.hidden), #add-doctor-modal:not(.hidden)");
            openModals.forEach(modal => modal.classList.add("hidden"));
        }
    });
});
