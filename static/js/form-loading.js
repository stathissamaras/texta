// static/js/form-loading.js
// Παράθυρο αναμονής μέχρι να φορτώσει η επόμενη σελίδα (π.χ. όταν φεύγουν email):
// - σε κάθε αποστολή φόρμας POST - εκτός από την αλλαγή γλώσσας και όποια φόρμα έχει data-no-loading
// - σε συνδέσμους με data-loading (π.χ. άνοιγμα νέου αιτήματος, που στέλνει emails)
(function () {
    "use strict";
    const element = document.getElementById("loading-modal");
    if (!element) {
        return;
    }

    const show = () => bootstrap.Modal.getOrCreateInstance(element).show();

    document.addEventListener("submit", (event) => {
        const form = event.target;
        if (event.defaultPrevented || form.method !== "post"
                || form.matches('[data-no-loading], [action$="/i18n/setlang/"]')) {
            return;
        }
        show();
    });

    // Μόνο απλό αριστερό κλικ - Ctrl/μεσαίο κλικ ανοίγουν νέα καρτέλα και η σελίδα μένει ίδια
    document.addEventListener("click", (event) => {
        const link = event.target.closest("a[data-loading]");
        if (!link || event.defaultPrevented || event.button !== 0
                || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) {
            return;
        }
        show();
    });

    // Επιστροφή με «Πίσω» (σελίδα από την cache του browser): το παράθυρο κλείνει
    window.addEventListener("pageshow", (event) => {
        if (event.persisted) {
            bootstrap.Modal.getOrCreateInstance(element).hide();
        }
    });
})();