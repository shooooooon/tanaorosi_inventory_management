// utils/dom-helpers.js

export function showSection(sectionName, onSectionShown) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });

    // Update navigation buttons
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.classList.remove('active');
    });

    const targetSection = document.getElementById(sectionName);
    const targetBtn = document.querySelector(`[data-section="${sectionName}"]`);

    if (targetSection && targetBtn) {
        targetSection.classList.add('active');
        targetBtn.classList.add('active');

        // Run the callback function which will handle initialization
        if (onSectionShown) {
            onSectionShown(sectionName);
        }
    }
}