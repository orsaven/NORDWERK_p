(() => {
  "use strict";

  const header = document.querySelector("[data-header]");

  if (header) {
    setUpHeader(header);
  }

  const quoteForm = document.querySelector("[data-quote-form]");

  if (quoteForm) {
    setUpQuoteForm(quoteForm);
  }

  const footerShare = document.querySelector("[data-footer-share]");

  if (footerShare) {
    setUpFooterShare(footerShare);
  }

  setUpReveals();

  function setUpReveals() {
    if (typeof window.IntersectionObserver !== "function" ||
        window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    const targets = document.querySelectorAll("[data-reveal]");

    if (targets.length === 0) return;

    const observer = new window.IntersectionObserver((entries, observer) => {
      for (const { isIntersecting, target } of entries) {
        if (!isIntersecting) continue;

        target.classList.add("is-revealed");
        observer.unobserve(target);
      }
    }, { rootMargin: "0px 0px -24px 0px", threshold: 0.08 });

    for (const target of targets) observer.observe(target);
  }

  function setUpHeader(header) {
    function updateScrolledState() {
      header.classList.toggle("is-scrolled", window.scrollY > 24);
    }

    updateScrolledState();
    window.addEventListener("scroll", updateScrolledState, { passive: true });

    const menuToggle = header.querySelector("[data-menu-toggle]");
    const menu = header.querySelector("[data-menu]");

    if (!menuToggle || !menu) return;

    const mobileLayout = window.matchMedia("(max-width: 980px)");
    const isMenuOpen = () => header.classList.contains("is-menu-open");

    function setMenuOpen(open) {
      const returnFocus = !open && mobileLayout.matches && menu.contains(document.activeElement);

      header.classList.toggle("is-menu-open", open);
      menuToggle.setAttribute("aria-expanded", String(open));

      if (returnFocus) menuToggle.focus({ preventScroll: true });
    }

    menuToggle.addEventListener("click", () => setMenuOpen(!isMenuOpen()));

    header.addEventListener("click", (event) => {
      const link = event.target.closest("a[href]");
      const modified = event.altKey || event.ctrlKey || event.metaKey || event.shiftKey;

      if (isMenuOpen() && link && !modified) setMenuOpen(false);
    });

    document.addEventListener("keydown", (event) => {
      if (event.key !== "Escape" || !isMenuOpen()) return;

      event.preventDefault();
      setMenuOpen(false);
      menuToggle.focus({ preventScroll: true });
    });

    mobileLayout.addEventListener("change", () => {
      const desktopFocusFallback = !mobileLayout.matches && document.activeElement === menuToggle;

      setMenuOpen(false);

      if (desktopFocusFallback) menu.querySelector("a[href]")?.focus({ preventScroll: true });
    });
  }

  function setUpQuoteForm(form) {
    const controls = form.querySelector("[data-form-controls]");
    const status = form.querySelector("[data-form-status]");
    const fields = Array.from(form.querySelectorAll("[data-form-field]"), (container) => ({
      control: container.querySelector("input, select, textarea"),
      error: container.querySelector("[data-field-error]"),
    }));

    if (!controls || !status || fields.length === 0 || fields.some(({ control, error }) => !control || !error)) return;

    function isInvalid({ control, error }) {
      const value = control.value.trim();
      const invalidPhone = control.type === "tel" && value !== "" &&
        (!/^\+?[\d\s().-]+$/.test(value) || value.replace(/\D/g, "").length < 7);
      const invalid = !control.validity.valid || (control.required && !value) || invalidPhone;

      if (invalid) {
        control.setAttribute("aria-invalid", "true");
        error.textContent = error.dataset.message;
      } else {
        control.removeAttribute("aria-invalid");
        error.textContent = "";
      }

      return invalid;
    }

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      status.textContent = "";

      const invalidFields = fields.filter(isInvalid);

      if (invalidFields.length > 0) {
        invalidFields[0].control.focus();
        return;
      }

      form.reset();
      status.textContent = status.dataset.message;
    });

    for (const field of fields) {
      field.control.addEventListener("input", () => {
        if (status.textContent) status.textContent = "";
        if (field.control.hasAttribute("aria-invalid")) isInvalid(field);
      });
    }

    form.noValidate = true;
    controls.disabled = false;
  }

  function setUpFooterShare(share) {
    const status = share.querySelector("[data-share-status]");
    const copyLink = share.querySelector("[data-copy-link]");

    if (!status || !copyLink) return;

    const page = new URL(window.location.href);
    page.search = "";
    page.hash = "";
    page.username = "";
    page.password = "";

    const pageUrl = page.href;
    const localPage = isLocalAddress(page);
    const shareDestinations = {
      linkedin: "https://www.linkedin.com/sharing/share-offsite/?url=",
      facebook: "https://www.facebook.com/sharer/sharer.php?u=",
    };

    for (const button of share.querySelectorAll("[data-share-network]")) {
      const destination = shareDestinations[button.dataset.shareNetwork];

      if (!destination) continue;

      button.addEventListener("click", () => {
        if (localPage) {
          status.textContent = status.dataset.local;
          return;
        }

        status.textContent = "";
        window.open(`${destination}${encodeURIComponent(pageUrl)}`, "_blank", "noopener,noreferrer");
      });
    }

    copyLink.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(pageUrl);
        status.textContent = status.dataset.copied;
      } catch {
        status.textContent = `${status.dataset.copyFailed} ${pageUrl}`;
      }
    });

    share.hidden = false;
  }

  function isLocalAddress(page) {
    if (page.protocol !== "http:" && page.protocol !== "https:") return true;

    const hostname = page.hostname.replace(/\.$/, "");
    const ipv4 = /^(\d+)\.(\d+)\.\d+\.\d+$/.exec(hostname);

    if (ipv4) return isLocalIpv4(Number(ipv4[1]), Number(ipv4[2]));

    if (hostname.startsWith("[")) {
      const mappedIpv4 = /^\[::ffff:([\da-f]+):[\da-f]+\]$/.exec(hostname);

      if (mappedIpv4) {
        const prefix = Number.parseInt(mappedIpv4[1], 16);
        return isLocalIpv4(prefix >> 8, prefix & 255);
      }

      return /^\[(?:::1?\]|f[cd]|fe[89ab])/.test(hostname);
    }

    return !hostname.includes(".") ||
      /\.(?:localhost|local|lan|internal|test|invalid|example|home\.arpa)$/.test(hostname);
  }

  function isLocalIpv4(first, second) {
    return first === 0 || first === 10 || first === 127 ||
      (first === 100 && second >= 64 && second <= 127) ||
      (first === 169 && second === 254) ||
      (first === 172 && second >= 16 && second <= 31) ||
      (first === 192 && second === 168);
  }
})();
