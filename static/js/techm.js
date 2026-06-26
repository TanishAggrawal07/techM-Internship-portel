/* =============================================================
   TechM Internship Portal — Main JS
   ============================================================= */

'use strict';

document.addEventListener('DOMContentLoaded', function () {

  /* ── Sidebar toggle (mobile) ── */
  const sidebar        = document.getElementById('sidebar');
  const sidebarOverlay = document.getElementById('sidebarOverlay');
  const sidebarToggle  = document.getElementById('sidebarToggle');

  function openSidebar() {
    sidebar?.classList.add('open');
    sidebarOverlay?.classList.add('show');
    document.body.style.overflow = 'hidden';
  }

  function closeSidebar() {
    sidebar?.classList.remove('open');
    sidebarOverlay?.classList.remove('show');
    document.body.style.overflow = '';
  }

  sidebarToggle?.addEventListener('click', openSidebar);
  sidebarOverlay?.addEventListener('click', closeSidebar);

  /* ── Auto-dismiss alerts ── */
  document.querySelectorAll('.alert-autohide').forEach(function (el) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
      bsAlert.close();
    }, 5000);
  });

  /* ── Active sidebar link ── */
  const currentPath = window.location.pathname;
  document.querySelectorAll('.sidebar-nav a').forEach(function (link) {
    const href = link.getAttribute('href');
    if (href && currentPath.startsWith(href) && href !== '/') {
      link.classList.add('active');
    }
  });

  /* ── Mark all notifications read ── */
  const markAllBtn = document.getElementById('markAllReadBtn');
  markAllBtn?.addEventListener('click', function () {
    fetch('/notifications/mark-all-read/', {
      method: 'POST',
      headers: {
        'X-CSRFToken': getCsrfToken(),
        'Content-Type': 'application/json'
      }
    }).then(function () {
      document.querySelectorAll('.notif-badge').forEach(el => el.remove());
      document.querySelectorAll('.notif-unread').forEach(el => el.classList.remove('notif-unread'));
    });
  });

  /* ── Country compliance fetch ── */
  const countrySelect = document.getElementById('id_country');
  if (countrySelect) {
    countrySelect.addEventListener('change', function () {
      const countryId = this.value;
      if (!countryId) return;

      fetch(`/candidates/api/country/${countryId}/compliance/`)
        .then(r => r.json())
        .then(function (data) {
          updateComplianceUI(data);
        })
        .catch(console.error);
    });
  }

  function updateComplianceUI(data) {
    const modelSelect  = document.getElementById('id_internship_model');
    const complianceBox = document.getElementById('compliance-info');

    if (complianceBox) {
      let html = `<strong>Compliance:</strong> `;
      if (data.internship_model === 'PAID_ONLY')   html += '<span class="badge badge-status-pending">Paid Only</span>';
      else if (data.internship_model === 'UNPAID_ONLY') html += '<span class="badge badge-status-submitted">Unpaid Only</span>';
      else html += '<span class="badge badge-status-approved">Paid or Unpaid</span>';

      if (data.requires_visa)  html += ' &nbsp;<span class="badge badge-status-held">Visa Required</span>';
      if (data.requires_noc)   html += ' &nbsp;<span class="badge badge-status-submitted">NOC Required</span>';
      if (data.compliance_notes) html += `<br><small class="text-muted mt-1 d-block">${data.compliance_notes}</small>`;

      complianceBox.innerHTML = html;
      complianceBox.style.display = 'block';
    }

    if (modelSelect) {
      Array.from(modelSelect.options).forEach(function (opt) {
        if (data.internship_model === 'PAID_ONLY')   opt.disabled = (opt.value === 'UNPAID');
        if (data.internship_model === 'UNPAID_ONLY') opt.disabled = (opt.value === 'PAID');
      });
    }

    // Show/hide visa field
    const visaRow = document.getElementById('visa-row');
    if (visaRow) {
      visaRow.style.display = data.requires_visa ? 'block' : 'none';
    }
  }

  /* ── Internship type toggle (Tech background) ── */
  const techBgYes = document.getElementById('techBgYes');
  const techBgNo  = document.getElementById('techBgNo');
  const typeField  = document.getElementById('id_internship_type');

  if (techBgYes && techBgNo && typeField) {
    techBgYes.addEventListener('change', function () {
      if (this.checked) typeField.value = 'TECHNICAL';
    });
    techBgNo.addEventListener('change', function () {
      if (this.checked) typeField.value = 'NON_TECHNICAL';
    });
  }

  /* ── File drag & drop ── */
  document.querySelectorAll('.upload-zone').forEach(function (zone) {
    const input = zone.querySelector('input[type="file"]');

    zone.addEventListener('click', function () { input?.click(); });

    zone.addEventListener('dragover', function (e) {
      e.preventDefault();
      zone.classList.add('dragover');
    });

    zone.addEventListener('dragleave', function () {
      zone.classList.remove('dragover');
    });

    zone.addEventListener('drop', function (e) {
      e.preventDefault();
      zone.classList.remove('dragover');
      if (input && e.dataTransfer.files.length) {
        input.files = e.dataTransfer.files;
        updateFileLabel(zone, e.dataTransfer.files[0].name);
      }
    });

    input?.addEventListener('change', function () {
      if (this.files.length) updateFileLabel(zone, this.files[0].name);
    });
  });

  function updateFileLabel(zone, name) {
    const label = zone.querySelector('.upload-zone-filename');
    if (label) label.textContent = name;
  }

  /* ── Score range display ── */
  document.querySelectorAll('input[type="range"].score-range').forEach(function (range) {
    const display = document.getElementById(range.id + '_display');
    if (display) {
      display.textContent = range.value;
      range.addEventListener('input', function () {
        display.textContent = this.value;
      });
    }
  });

  /* ── Confirm before form submit (dangerous actions) ── */
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(this.dataset.confirm)) e.preventDefault();
    });
  });

  /* ── Tooltip init (Bootstrap 5) ── */
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(function (el) {
    new bootstrap.Tooltip(el);
  });

  /* ── Helper: get CSRF token ── */
  function getCsrfToken() {
    const cookie = document.cookie.split('; ')
      .find(row => row.startsWith('csrftoken='));
    return cookie ? cookie.split('=')[1] : '';
  }

  /* ── Character counter ── */
  document.querySelectorAll('[data-char-counter]').forEach(function (el) {
    const target = document.getElementById(el.dataset.charCounter);
    if (!target) return;
    target.addEventListener('input', function () {
      el.textContent = this.value.length;
    });
    el.textContent = target.value.length;
  });

});
