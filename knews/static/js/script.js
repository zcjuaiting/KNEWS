(function () {
    'use strict';

    const navbar = document.querySelector('.knews-navbar');

    function updateNavbarShadow() {
        if (!navbar) return;
        if (window.scrollY > 10) {
            navbar.style.boxShadow = '0 4px 20px rgba(7, 22, 49, 0.45)';
        } else {
            navbar.style.boxShadow = '0 2px 12px rgba(7, 22, 49, 0.35)';
        }
    }

    window.addEventListener('scroll', updateNavbarShadow, { passive: true });
    updateNavbarShadow();

    const searchForms = document.querySelectorAll('form[role="search"]');

    searchForms.forEach(function (form) {
        form.addEventListener('submit', function () {
            const btn = form.querySelector('button[type="submit"]');
            if (!btn) return;

            const label = btn.querySelector('.btn-label');
            const spinner = btn.querySelector('.spinner-border');

            btn.disabled = true;

            if (label) label.textContent = 'Searching…';
            if (spinner) spinner.classList.remove('d-none');
        });
    });

    const alerts = document.querySelectorAll('.alert[data-auto-dismiss]');
    alerts.forEach(function (alertEl) {
        setTimeout(function () {
            const bsAlert = window.bootstrap && bootstrap.Alert.getOrCreateInstance(alertEl);
            if (bsAlert) bsAlert.close();
        }, 5000);
    });

    const heroSearchInput = document.getElementById('searchInput');
    if (heroSearchInput) {
        heroSearchInput.focus();
    }
})();