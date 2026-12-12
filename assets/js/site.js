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

  var docEl = document.documentElement;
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

    // Close after choosing a link, on Escape, or when resizing up.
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

  /* ---------- Itinerary filters ---------- */
  var chips = document.querySelectorAll("[data-filter]");
  var cards = document.querySelectorAll("[data-region]");

  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      var filter = chip.getAttribute("data-filter");

      chips.forEach(function (other) {
        other.setAttribute("aria-pressed", other === chip ? "true" : "false");
      });

      cards.forEach(function (card) {
        var match = filter === "all" || card.getAttribute("data-region") === filter;
        card.hidden = !match;
      });
    });
  });

  /* ---------- Copy to clipboard ---------- */
  document.querySelectorAll("[data-copy]").forEach(function (button) {
    button.addEventListener("click", function () {
      var value = button.getAttribute("data-copy");
      var original = button.textContent;

      function done() {
        button.textContent = "Copied";
        setTimeout(function () {
          button.textContent = original;
        }, 1800);
      }

      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(value).then(done).catch(fallback);
      } else {
        fallback();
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
    });
  });

  /* ---------- Request form -> email draft ---------- */
  var form = document.querySelector("[data-request-form]");

  if (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();

      if (!form.checkValidity()) {
        form.reportValidity();
        return;
      }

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
        "Hi " + CONTACT.name + " team,",
        "",
        "I'd love help planning a custom trip. Here are the details:",
        "",
        "Name: " + get("name"),
        "Email: " + get("email"),
        "Destination(s): " + get("destination"),
        "Travel dates: " + get("dates"),
        "Travellers: " + get("travellers"),
        "Pace: " + get("pace"),
        "Budget: " + get("budget"),
        "Interests: " + (interests || "—"),
        "",
        "A little more:",
        get("notes") || "—",
        "",
        "Sent from the Bhattacharya – Custom Travel Itineraries website."
      ];

      var body = lines.join("\r\n");
      var mailto =
        "mailto:" +
        CONTACT.email +
        "?subject=" +
        encodeURIComponent(subject) +
        "&body=" +
        encodeURIComponent(body);

      var status = form.querySelector(".form-status");
      if (status) {
        status.innerHTML =
          "Opening your email app with the request filled in. Nothing has been sent yet — press send there.<br><br>" +
          "No email app? <a href=\"" + mailto + "\">Open the message directly</a> or write to " +
          "<a href=\"mailto:" + CONTACT.email + "\">" + CONTACT.email + "</a>.";
        status.classList.add("is-visible");
      }

      window.location.href = mailto;
    });
  }
})();
