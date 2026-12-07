/**
 * ScholarIQ - Authentication UI Micro-Interactions & Client Validation
 */

document.addEventListener('DOMContentLoaded', () => {
  initPasswordToggles();
  initPasswordStrength();
  initFormSubmissions();
  initDemoCredentials();
  initRoleSelector();
});

/**
 * Password Visibility Toggle
 */
function initPasswordToggles() {
  const toggleBtns = document.querySelectorAll('.auth-toggle-btn');
  toggleBtns.forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      const targetId = btn.getAttribute('data-target');
      const input = document.getElementById(targetId);
      if (!input) return;

      const isPassword = input.getAttribute('type') === 'password';
      input.setAttribute('type', isPassword ? 'text' : 'password');

      // Update Icon
      const icon = btn.querySelector('svg');
      if (icon) {
        if (isPassword) {
          // Eye Off icon
          icon.innerHTML = `<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858-5.908a10.03 10.03 0 014.122-.963c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21M3 3l18 18" />`;
          btn.setAttribute('aria-label', 'Hide password');
        } else {
          // Eye icon
          icon.innerHTML = `<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" /><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />`;
          btn.setAttribute('aria-label', 'Show password');
        }
      }
    });
  });
}

/**
 * Password Strength Indicator (For Registration)
 */
function initPasswordStrength() {
  const passwordInput = document.getElementById('password');
  const meterBar = document.getElementById('password-meter');
  const meterText = document.getElementById('password-strength-label');
  const confirmInput = document.getElementById('confirm_password');
  const matchError = document.getElementById('password-match-error');

  if (!passwordInput || !meterBar) return;

  const segments = meterBar.querySelectorAll('.password-meter-segment');

  passwordInput.addEventListener('input', () => {
    const val = passwordInput.value;
    const score = evaluateStrength(val);

    // Update Segments
    segments.forEach((seg, idx) => {
      if (val.length === 0) {
        seg.style.backgroundColor = '#CBD5E1';
      } else if (idx < score) {
        if (score === 1) seg.style.backgroundColor = '#EF4444'; // Weak
        else if (score === 2) seg.style.backgroundColor = '#F59E0B'; // Moderate
        else seg.style.backgroundColor = '#10B981'; // Strong
      } else {
        seg.style.backgroundColor = '#CBD5E1';
      }
    });

    // Update Label
    if (meterText) {
      if (val.length === 0) {
        meterText.textContent = 'Password strength';
        meterText.style.color = '#64748B';
      } else if (score === 1) {
        meterText.textContent = 'Weak password';
        meterText.style.color = '#EF4444';
      } else if (score === 2) {
        meterText.textContent = 'Moderate strength';
        meterText.style.color = '#F59E0B';
      } else {
        meterText.textContent = 'Strong password';
        meterText.style.color = '#10B981';
      }
    }

    if (confirmInput && confirmInput.value) {
      checkPasswordMatch();
    }
  });

  if (confirmInput) {
    confirmInput.addEventListener('input', checkPasswordMatch);
  }

  function checkPasswordMatch() {
    if (!matchError) return;
    if (confirmInput.value && confirmInput.value !== passwordInput.value) {
      matchError.classList.remove('d-none');
    } else {
      matchError.classList.add('d-none');
    }
  }
}

function evaluateStrength(password) {
  if (!password) return 0;
  let score = 0;
  if (password.length >= 8) score++;
  if (/[A-Z]/.test(password) && /[0-9]/.test(password)) score++;
  if (password.length >= 10 && /[^A-Za-z0-9]/.test(password)) score++;
  return Math.min(3, Math.max(1, score));
}

/**
 * Client Form Submission & Loading State
 */
function initFormSubmissions() {
  const forms = document.querySelectorAll('.auth-form');

  forms.forEach(form => {
    form.addEventListener('submit', (e) => {
      const submitBtn = form.querySelector('button[type="submit"]');
      if (!submitBtn) return;

      // Validate required fields
      const inputs = form.querySelectorAll('input[required]');
      let isValid = true;
      inputs.forEach(input => {
        if (!input.value.trim()) {
          isValid = false;
          input.classList.add('is-invalid');
        } else {
          input.classList.remove('is-invalid');
        }
      });

      if (!isValid) {
        e.preventDefault();
        return;
      }

      // Check confirm password if on register form
      const confirmInput = form.querySelector('#confirm_password');
      const passwordInput = form.querySelector('#password');
      if (confirmInput && passwordInput && confirmInput.value !== passwordInput.value) {
        e.preventDefault();
        const matchError = document.getElementById('password-match-error');
        if (matchError) matchError.classList.remove('d-none');
        return;
      }

      // Activate Loading State
      submitBtn.disabled = true;
      const originalText = submitBtn.getAttribute('data-loading-text') || 'Processing...';
      submitBtn.innerHTML = `<span class="spinner-auth" role="status" aria-hidden="true"></span> <span>${originalText}</span>`;
    });
  });
}

/**
 * Quick Demo Credentials Auto-Fill
 */
function initDemoCredentials() {
  const demoChips = document.querySelectorAll('.btn-demo-chip');
  const emailInput = document.getElementById('email');
  const passwordInput = document.getElementById('password');

  demoChips.forEach(chip => {
    chip.addEventListener('click', () => {
      const email = chip.getAttribute('data-email');
      const pass = chip.getAttribute('data-pass');

      if (emailInput && email) {
        emailInput.value = email;
        emailInput.classList.remove('is-invalid');
      }
      if (passwordInput && pass) {
        passwordInput.value = pass;
        passwordInput.classList.remove('is-invalid');
      }

      // Flash highlight effect on inputs
      [emailInput, passwordInput].forEach(inp => {
        if (inp) {
          inp.style.borderColor = '#4F46E5';
          inp.style.boxShadow = '0 0 0 4px rgba(79, 70, 229, 0.2)';
          setTimeout(() => {
            inp.style.borderColor = '';
            inp.style.boxShadow = '';
          }, 800);
        }
      });
    });
  });
}

/**
 * Role Selection Cards Logic
 */
function initRoleSelector() {
  const roleCards = document.querySelectorAll('.role-option-card');
  const hiddenSelect = document.getElementById('role');

  roleCards.forEach(card => {
    card.addEventListener('click', () => {
      roleCards.forEach(c => c.classList.remove('selected'));
      card.classList.add('selected');

      const val = card.getAttribute('data-value');
      if (hiddenSelect) {
        hiddenSelect.value = val;
      }
      const radio = card.querySelector('input[type="radio"]');
      if (radio) {
        radio.checked = true;
      }
    });
  });
}
