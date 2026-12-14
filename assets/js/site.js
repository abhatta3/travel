/* =========================================================
   Bhattacharya – Custom Travel Itineraries — small, dependency-free site script
   ---------------------------------------------------------
   IMPORTANT: update CONTACT below to change the booking email.
   ========================================================= */

(function () {
  "use strict";

  var CONTACT = {
    email: "mmt.trvl@gmail.com",
    name: "Bhattacharya – Custom Travel Itineraries"
  };

  var header = document.querySelector(".site-header");
  var navToggle = document.querySelector(".nav-toggle");

  /* ---------- Sticky header state ---------- */
  function onScroll() {
    if (!header) return;
    header.classList.toggle("is-scrolled", window.scrollY > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- Mobile navigation ---------- */
  function closeNav() {
    if (!header) return;
    header.classList.remove("nav-open");
    if (navToggle) navToggle.setAttribute("aria-expanded", "false");
  }

  if (navToggle && header) {
    navToggle.addEventListener("click", function () {
      var open = header.classList.toggle("nav-open");
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });

    document.querySelectorAll(".site-nav a").forEach(function (link) {
      link.addEventListener("click", closeNav);
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeNav();
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth > 900) closeNav();
    });
  }

  /* ---------- Reveal on scroll ---------- */
  var revealItems = document.querySelectorAll(".reveal");
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (revealItems.length) {
    if ("IntersectionObserver" in window && !reduceMotion) {
      var observer = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (entry) {
            if (entry.isIntersecting) {
              entry.target.classList.add("is-visible");
              observer.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
      );
      revealItems.forEach(function (item) {
        observer.observe(item);
      });
    } else {
      revealItems.forEach(function (item) {
        item.classList.add("is-visible");
      });
    }
  }

  /* ---------- Current year ---------- */
  document.querySelectorAll("[data-year]").forEach(function (node) {
    node.textContent = new Date().getFullYear();
  });

  /* ---------- Copy to clipboard ---------- */
  function copyText(value, button, doneLabel) {
    var original = button.textContent;

    function done() {
      button.textContent = doneLabel || "Copied";
      setTimeout(function () {
        button.textContent = original;
      }, 1800);
    }

    function fallback() {
      var temp = document.createElement("textarea");
      temp.value = value;
      temp.setAttribute("readonly", "");
      temp.style.position = "absolute";
      temp.style.left = "-9999px";
      document.body.appendChild(temp);
      temp.select();
      try {
        document.execCommand("copy");
        done();
      } catch (err) {
        button.textContent = "Select & copy";
      }
      document.body.removeChild(temp);
    }

    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(value).then(done).catch(fallback);
    } else {
      fallback();
    }
  }

  document.querySelectorAll("[data-copy]").forEach(function (button) {
    button.addEventListener("click", function () {
      copyText(button.getAttribute("data-copy"), button);
    });
  });

  /* ---------- Request form -> email draft ---------- */
  var form = document.querySelector("[data-request-form]");

  function buildRequest() {
    var data = new FormData(form);
    var get = function (key) {
      return String(data.get(key) || "").trim();
    };

    var interests = Array.prototype.map
      .call(form.querySelectorAll('input[name="interests"]:checked'), function (input) {
        return input.value;
      })
      .join(", ");

    var destination = get("destination") || "somewhere wonderful";
    var subject = "Custom itinerary request — " + destination;

    var lines = [
      "Hello Bhattacharya – Custom Travel Itineraries,",
      "",
      "I would like help planning a custom trip. Here are the details:",
      "",
      "Name: " + get("name"),
      "Email: " + get("email"),
      "Destination(s): " + get("destination"),
      "Departing from: " + (get("departure") || "—"),
      "Travel dates: " + get("dates"),
      "Travellers: " + get("travellers"),
      "Children's ages: " + (get("child_ages") || "—"),
      "Pace: " + get("pace"),
      "Budget (USD): " + get("budget"),
      "Room &amp; sleeping: " + (get("sleeping") || "—"),
      "Interests: " + (interests || "—"),
      "",
      "A little more:",
      get("notes") || "—",
      "",
      "Sent from the request form at https://abhatta3.github.io/travel/request.html"
    ];

    var body = lines.join("\r\n");
    var mailto =
      "mailto:" +
      CONTACT.email +
      "?subject=" +
      encodeURIComponent(subject) +
      "&body=" +
      encodeURIComponent(body);

    return { subject: subject, body: body, mailto: mailto };
  }

  if (form) {
    var status = form.querySelector(".form-status");

    form.addEventListener("submit", function (event) {
      event.preventDefault();

      if (!form.checkValidity()) {
        form.reportValidity();
        return;
      }

      var request = buildRequest();

      if (status) {
        status.innerHTML =
          "Opening your email app with the request filled in. Nothing has been sent yet — press send there.<br><br>" +
          "If nothing opens, use <strong>Copy request text</strong> above, or <a href=\"" +
          request.mailto +
          "\">open the message directly</a>. You can also write to " +
          "<a href=\"mailto:" +
          CONTACT.email +
          "\">" +
          CONTACT.email +
          "</a>.";
        status.classList.add("is-visible");
      }

      window.location.href = request.mailto;
    });

    var copyRequest = form.querySelector("[data-copy-request]");
    if (copyRequest) {
      copyRequest.addEventListener("click", function () {
        if (!form.checkValidity()) {
          form.reportValidity();
          return;
        }
        var request = buildRequest();
        copyText("Subject: " + request.subject + "\n\n" + request.body, copyRequest, "Copied request");
      });
    }

    var gmailButton = form.querySelector("[data-gmail]");
    if (gmailButton) {
      gmailButton.addEventListener("click", function () {
        if (!form.checkValidity()) {
          form.reportValidity();
          return;
        }
        var request = buildRequest();
        var isMobile = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(
          navigator.userAgent
        );

        if (isMobile) {
          // Mobile: open pre-filled Gmail compose in the browser (works without the Gmail app)
          var gmailWeb =
            "https://mail.google.com/mail/?view=compose&to=" +
            encodeURIComponent(CONTACT.email) +
            "&su=" +
            encodeURIComponent(request.subject) +
            "&body=" +
            encodeURIComponent(request.body);
          window.location.href = gmailWeb;
        } else {
          // Desktop: open Gmail compose in a new tab
          var gmailDesktop =
            "https://mail.google.com/mail/?view=compose&to=" +
            encodeURIComponent(CONTACT.email) +
            "&su=" +
            encodeURIComponent(request.subject) +
            "&body=" +
            encodeURIComponent(request.body);
          window.open(gmailDesktop, "_blank");
        }
      });
    }

    var travellersSelect = form.querySelector("#travellers");
    var familyAges = form.querySelector(".family-ages");
    function toggleFamilyAges() {
      if (familyAges && travellersSelect) {
        var val = travellersSelect.value;
        familyAges.style.display =
          val === "Family with young children" ||
          val === "Family with teenagers" ||
          val === "Multigenerational group"
            ? "block"
            : "none";
      }
    }
    if (travellersSelect) {
      travellersSelect.addEventListener("change", toggleFamilyAges);
      toggleFamilyAges();
    }
  }
})();
