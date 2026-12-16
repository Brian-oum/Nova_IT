document.addEventListener("DOMContentLoaded", () => {
  // ======================
// PRELOADER
// ======================
const preloader = document.getElementById("preloader");
const preloaderStart = Date.now();
// Was 3400ms — a HARD minimum delay before any content became visible,
// regardless of actual load speed. That's what was showing up as several
// seconds of blank/loading-only frames in PageSpeed's filmstrip and
// tanking FCP/LCP. This is now just enough to avoid a jarring instant
// flash on fast connections, not a fixed wait.
const PRELOADER_MIN_TIME = 500; // ms

const bootLineEl = document.getElementById("boot-line");
const percentEl = document.querySelector(".loading-percent");
const bootMessages = [
  "Booting system...",
  "Loading modules...",
  "Connecting services...",
  "Almost ready..."
];
let bootIndex = 0;
let bootInterval = bootLineEl
  ? setInterval(() => {
      bootIndex = (bootIndex + 1) % bootMessages.length;
      bootLineEl.textContent = bootMessages[bootIndex];
    }, 750)
  : null;

let pageFullyLoaded = false;
function tickPercent() {
  if (!percentEl) return;
  const elapsed = Date.now() - preloaderStart;
  const cap = pageFullyLoaded ? PRELOADER_MIN_TIME : PRELOADER_MIN_TIME * 0.9;
  const pct = Math.min(Math.round((Math.min(elapsed, cap) / PRELOADER_MIN_TIME) * 100), 100);
  percentEl.textContent = pct + "%";
  if (pct < 100) requestAnimationFrame(tickPercent);
}
tickPercent();

function dismissPreloader() {
  if (!preloader || preloader.dataset.dismissed) return;
  preloader.dataset.dismissed = "true";
  pageFullyLoaded = true;
  const elapsed = Date.now() - preloaderStart;
  const remaining = Math.max(PRELOADER_MIN_TIME - elapsed, 0);

  setTimeout(() => {
    if (bootInterval) clearInterval(bootInterval);
    if (bootLineEl) bootLineEl.textContent = "Ready.";
    if (percentEl) percentEl.textContent = "100%";
    preloader.classList.add("fade-out");
    setTimeout(() => {
      preloader.style.display = "none";
    }, 600); // Matches the fade transition in CSS
  }, remaining);
}

// Dismiss as soon as the DOM + critical above-the-fold content is ready,
// instead of window "load" — which blocks until every image, iframe, and
// script on the ENTIRE page has finished, including things far below the
// fold. That full-page wait was compounding with the fixed delay above
// to keep the overlay up for several extra seconds on slow connections.
dismissPreloader();


  // ======================
  // Menu Toggle & Dropdown on Mobile
  // ======================
  const menuToggle = document.getElementById('menu-toggle');
  const navbar = document.getElementById('navbar');
  const dropdownLinks = document.querySelectorAll('.dropdown > a');

  menuToggle?.addEventListener('click', () => {
    navbar?.classList.toggle('active');
    menuToggle.classList.toggle('active');

    // ✅ Always show header when menu is open
    document.body.classList.remove('header-hidden');
  });

  dropdownLinks.forEach(link => {
    link.addEventListener('click', (e) => {
      if (window.innerWidth <= 768) {
        e.preventDefault();
        link.parentElement.classList.toggle('active');
      }
    });
  });

  // ======================
  // Scroll Header Hide/Show (Fixed for Mobile)
  // ======================
  let lastScrollY = window.scrollY;

  window.addEventListener('scroll', () => {
    const currentScroll = window.scrollY;
    const isMenuOpen = navbar?.classList.contains('active');

    // 🧩 Skip header hiding when the mobile menu is open
    if (!isMenuOpen) {
      if (currentScroll > lastScrollY && currentScroll > 100) {
        // Scrolling down → hide header
        document.body.classList.add('header-hidden');
      } else {
        // Scrolling up → show header
        document.body.classList.remove('header-hidden');
      }
    }

    lastScrollY = currentScroll;
  });

  // ======================
  // WhatsApp Get Quote Buttons
  // ======================
  const whatsappNumber = "254700780203";
  document.querySelectorAll(".get-quote").forEach(btn => {
    btn.addEventListener("click", e => {
      e.preventDefault();
      const product = btn.getAttribute("data-product");
      const message = `Hello! I'm interested in getting a quote for ${product}. Please share more details.`;
      const url = `https://wa.me/${whatsappNumber}?text=${encodeURIComponent(message)}`;
      window.open(url, "_blank");
    });
  });

  // ======================
  // Footer Year Update
  // ======================
  const yearEl = document.getElementById("year");
  if (yearEl) yearEl.textContent = new Date().getFullYear();

  // ======================
  // Stat Counter (scroll-triggered count-up)
  // ======================
  const statNumbers = document.querySelectorAll('.stat-number[data-target]');
  if (statNumbers.length) {
    const animateCount = (el) => {
      const target = parseFloat(el.getAttribute('data-target')) || 0;
      const suffix = el.getAttribute('data-suffix') || '';
      const isInteger = Number.isInteger(target);
      const duration = 1600; // ms
      const startTime = performance.now();

      const tick = (now) => {
        const progress = Math.min((now - startTime) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
        const current = target * eased;
        el.textContent = (isInteger ? Math.round(current) : current.toFixed(1)) + suffix;

        if (progress < 1) {
          requestAnimationFrame(tick);
        } else {
          el.textContent = (isInteger ? target : target.toFixed(1)) + suffix;
        }
      };
      requestAnimationFrame(tick);
    };

    const statObserver = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting && !entry.target.dataset.counted) {
          entry.target.dataset.counted = "true";
          animateCount(entry.target);
          statObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.4 });

    statNumbers.forEach(el => statObserver.observe(el));
  }

  // ======================
  // Animate on Scroll
  // ======================
  const animateElements = document.querySelectorAll('[data-animate]');
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('animate');
        observer.unobserve(entry.target);
      }
    });
  });
  animateElements.forEach(el => observer.observe(el));

  // Reveal on scroll fallback
  const revealOnScroll = () => {
    animateElements.forEach(item => {
      const rect = item.getBoundingClientRect();
      if (rect.top < window.innerHeight - 100) {
        item.classList.add("visible");
      }
    });
  };
  window.addEventListener("scroll", revealOnScroll);
  revealOnScroll();

  // ======================
  // Our Solutions Carousel
  // ======================
  const solutionSlides = document.querySelectorAll('.solution-slide');
  const solutionsIndexEl = document.querySelector('.index-current');
  const solutionsPrevBtn = document.querySelector('.solutions-prev');
  const solutionsNextBtn = document.querySelector('.solutions-next');

  if (solutionSlides.length) {
    let solutionIndex = 0;
    const totalSolutions = solutionSlides.length;

    const showSolution = (index) => {
      solutionSlides.forEach((slide, i) => {
        slide.classList.toggle('active', i === index);
      });
      if (solutionsIndexEl) {
        solutionsIndexEl.textContent = String(index + 1).padStart(2, '0');
      }
      solutionIndex = index;
    };

    solutionsNextBtn?.addEventListener('click', () => {
      showSolution((solutionIndex + 1) % totalSolutions);
    });

    solutionsPrevBtn?.addEventListener('click', () => {
      showSolution((solutionIndex - 1 + totalSolutions) % totalSolutions);
    });

    showSolution(0);
  }

  // ======================
  // Slider
  // ======================
  const slides = document.querySelectorAll('.slider__slide');
  const dotsContainer = document.querySelector('.slider__dots');
  if (slides.length && dotsContainer) {
    let currentIndex = 0;

    // Create dots dynamically
    slides.forEach((_, i) => {
      const dot = document.createElement('button');
      dot.type = 'button';
      dot.setAttribute('aria-label', `Go to slide ${i + 1} of ${slides.length}`);
      dot.addEventListener('click', () => showSlide(i));
      dotsContainer.appendChild(dot);
    });

    const dots = dotsContainer.querySelectorAll('button');

    function showSlide(index) {
      slides.forEach((slide, i) => {
        slide.classList.toggle('active', i === index);
        dots[i].classList.toggle('active', i === index);
        dots[i].setAttribute('aria-current', i === index ? 'true' : 'false');
      });
      currentIndex = index;
    }

    function autoSlide() {
      currentIndex = (currentIndex + 1) % slides.length;
      showSlide(currentIndex);
    }

    setInterval(autoSlide, 8000); // Adjusted to 8 seconds for typical UX
    showSlide(0);
  }

  // ======================
  // Clients Slider
  // ======================
  const track = document.querySelector(".clients-track");
  const clientSlides = document.querySelectorAll(".client-slide");
  const clientDots = document.querySelectorAll(".clients-dots .dot");

  if (track && clientSlides.length && clientDots.length) {
    let currentIndex = 0;
    const totalSlides = clientSlides.length;

    function showClientSlide(index) {
      track.style.transform = `translateX(-${index * 100}%)`;
      clientDots.forEach(dot => dot.classList.remove("active"));
      clientDots[index].classList.add("active");
    }

    clientDots.forEach((dot, i) => {
      dot.addEventListener("click", () => {
        currentIndex = i;
        showClientSlide(currentIndex);
      });
    });

    setInterval(() => {
      currentIndex = (currentIndex + 1) % totalSlides;
      showClientSlide(currentIndex);
    }, 4000);

    showClientSlide(currentIndex);
  }

  // ======================
  // Client Testimonials Slideshow
  // ======================
  const testimonialSlides = document.querySelectorAll('.testimonial-slide');
  const testimonialDots = document.querySelectorAll('.testimonial-dots .dot');

  if (testimonialSlides.length) {
    let testimonialIndex = 0;
    const totalTestimonials = testimonialSlides.length;

    const showTestimonial = (index) => {
      testimonialSlides.forEach((slide, i) => {
        slide.classList.toggle('active', i === index);
      });
      testimonialDots.forEach((dot, i) => {
        dot.classList.toggle('active', i === index);
      });
      testimonialIndex = index;
    };

    testimonialDots.forEach((dot, i) => {
      dot.addEventListener('click', () => showTestimonial(i));
    });

    if (totalTestimonials > 1) {
      setInterval(() => {
        showTestimonial((testimonialIndex + 1) % totalTestimonials);
      }, 6000);
    }

    showTestimonial(0);
  }

  // ======================
  // FAQ Accordion
  // ======================
  const faqItems = document.querySelectorAll('.faq-item');
  faqItems.forEach(item => {
    const question = item.querySelector('.faq-question');
    question?.addEventListener('click', () => {
      const isActive = item.classList.contains('active');

      faqItems.forEach(other => {
        other.classList.remove('active');
        other.querySelector('.faq-question')?.setAttribute('aria-expanded', 'false');
      });

      if (!isActive) {
        item.classList.add('active');
        question.setAttribute('aria-expanded', 'true');
      }
    });
  });

  // =======================
  // MODAL FUNCTIONALITY
  // =======================
  const modal = document.querySelector(".modal");
  if (modal) {
    const modalImage = modal.querySelector(".modal-content img");
    const modalTitle = modal.querySelector(".modal-content h3");
    const modalDescription = modal.querySelector(".modal-content p");
    const reviewsContainer = modal.querySelector(".reviews-section");
    const featuresContainer = modal.querySelector(".features-section");
    const modalClose = modal.querySelector(".modal-close");
    const readMoreButtons = document.querySelectorAll(".read-more");

    readMoreButtons.forEach(button => {
      button.addEventListener("click", (e) => {
        e.preventDefault();

        // Retrieve data attributes
        const product = button.getAttribute("data-product");
        const imageSrc = button.getAttribute("data-image");
        const description = button.getAttribute("data-description");
        const reviewsData = button.getAttribute("data-reviews");
        const featuresData = button.getAttribute("data-features");

        // Fill modal content
        modalImage.src = imageSrc;
        modalTitle.textContent = product;
        modalDescription.textContent = description;

        // Features list
        featuresContainer.innerHTML = "";
        try {
          const features = JSON.parse(featuresData);
          if (features.length > 0) {
            const featuresHTML = features.map(f => `<li>${f}</li>`).join("");
            featuresContainer.innerHTML = `
              <h4>Key Features:</h4>
              <ul class="feature-list">${featuresHTML}</ul>
            `;
          }
        } catch (err) {
          console.error("Invalid features JSON:", err);
        }

        // Reviews list
        reviewsContainer.innerHTML = "";
        try {
          const reviews = JSON.parse(reviewsData);
          if (reviews.length > 0) {
            const reviewsHTML = reviews.map(r => `
              <div class="review-item">
                <p>"${r.review}"</p>
                <small>- ${r.name}</small>
              </div>
            `).join("");
            reviewsContainer.innerHTML = `
              <h4>Customer Reviews:</h4>
              ${reviewsHTML}
            `;
          }
        } catch (err) {
          console.error("Invalid reviews JSON:", err);
        }

        // Show modal
        modal.classList.add("show");
        document.body.classList.add("modal-open");
      });
    });

    // Close modal
    modalClose.addEventListener("click", () => {
      modal.classList.remove("show");
      document.body.classList.remove("modal-open");
    });

    // Close when clicking outside
    modal.addEventListener("click", (e) => {
      if (e.target === modal) {
        modal.classList.remove("show");
        document.body.classList.remove("modal-open");
      }
    });
  }

  // ======================
  // COOKIE CONSENT
  // ======================
  const COOKIE_NAME = "ns_cookie_consent";
  const COOKIE_DAYS = 180;

  function setCookie(name, value, days) {
    const date = new Date();
    date.setTime(date.getTime() + days * 24 * 60 * 60 * 1000);
    document.cookie = `${name}=${encodeURIComponent(value)}; expires=${date.toUTCString()}; path=/; SameSite=Lax`;
  }

  function getCookie(name) {
    const match = document.cookie.match(new RegExp("(?:^|; )" + name + "=([^;]*)"));
    return match ? decodeURIComponent(match[1]) : null;
  }

  function getConsent() {
    const raw = getCookie(COOKIE_NAME) || localStorage.getItem(COOKIE_NAME);
    if (!raw) return null;
    try {
      return JSON.parse(raw);
    } catch (err) {
      return null;
    }
  }

  function applyConsent(consent) {
    // Only fire tracking scripts once the visitor has actually opted in
    if (consent.marketing && typeof window.__loadMetaPixel === "function") {
      window.__loadMetaPixel();
    }
    // Add analytics scripts the same way, e.g.:
    if (consent.analytics && typeof window.__loadAnalytics === "function") window.__loadAnalytics();
  }

  function saveConsent(partial) {
    const payload = {
      necessary: true,
      analytics: !!partial.analytics,
      marketing: !!partial.marketing,
      timestamp: new Date().toISOString()
    };
    const serialized = JSON.stringify(payload);
    setCookie(COOKIE_NAME, serialized, COOKIE_DAYS);
    localStorage.setItem(COOKIE_NAME, serialized);
    applyConsent(payload);
    return payload;
  }

  const cookieBanner = document.getElementById("cookie-banner");
  const cookieModal = document.getElementById("cookie-modal");
  const analyticsToggle = document.getElementById("consent-analytics");
  const marketingToggle = document.getElementById("consent-marketing");

  const showBanner = () => cookieBanner?.classList.add("show");
  const hideBanner = () => cookieBanner?.classList.remove("show");

  const openCookieModal = () => {
    if (!cookieModal) return;
    const existing = getConsent();
    if (analyticsToggle) analyticsToggle.checked = existing ? existing.analytics : true;
    if (marketingToggle) marketingToggle.checked = existing ? existing.marketing : true;
    cookieModal.classList.add("show");
    document.body.classList.add("modal-open");
  };

  const closeCookieModal = () => {
    cookieModal?.classList.remove("show");
    document.body.classList.remove("modal-open");
  };

  const existingConsent = getConsent();
  if (existingConsent) {
    applyConsent(existingConsent);
  } else if (cookieBanner) {
    // Let the preloader + entrance settle before asking for consent
    window.addEventListener("load", () => {
      setTimeout(showBanner, PRELOADER_MIN_TIME + 700);
    });
  }

  document.getElementById("cookie-accept-all")?.addEventListener("click", () => {
    saveConsent({ analytics: true, marketing: true });
    hideBanner();
  });

  document.getElementById("cookie-reject")?.addEventListener("click", () => {
    saveConsent({ analytics: false, marketing: false });
    hideBanner();
  });

  document.getElementById("cookie-manage")?.addEventListener("click", () => {
    hideBanner();
    openCookieModal();
  });

  document.querySelectorAll(".open-cookie-settings").forEach(link => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      openCookieModal();
    });
  });

  document.getElementById("cookie-modal-close")?.addEventListener("click", closeCookieModal);
  document.getElementById("cookie-modal-cancel")?.addEventListener("click", closeCookieModal);

  document.getElementById("cookie-modal-save")?.addEventListener("click", () => {
    saveConsent({
      analytics: !!analyticsToggle?.checked,
      marketing: !!marketingToggle?.checked
    });
    closeCookieModal();
  });

  cookieModal?.addEventListener("click", (e) => {
    if (e.target === cookieModal) closeCookieModal();
  });
});