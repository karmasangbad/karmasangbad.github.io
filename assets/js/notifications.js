// KarmaSangbad Browser Notification Opt-In & Update Detector
(function () {
  const DISMISS_KEY = "ks_notif_dismissed_at";
  const LAST_QUIZ_KEY = "ks_last_notified_quiz_date";
  const LAST_POST_KEY = "ks_last_notified_post_url";
  const DISMISS_TTL_MS = 3 * 24 * 60 * 60 * 1000; // 3 days

  let swReg = null;

  async function registerSW() {
    if (!("serviceWorker" in navigator)) return null;
    try {
      swReg = await navigator.serviceWorker.register("/sw.js");
      return swReg;
    } catch (err) {
      console.warn("[Notifications] SW registration failed:", err);
      return null;
    }
  }

  async function showLocalNotification(title, body, targetUrl) {
    if (!("Notification" in window) || Notification.permission !== "granted") return;
    const options = {
      body: body,
      icon: "https://karmasangbad.github.io/assets/banners/fb_sample_all_india_test.png",
      badge: "https://karmasangbad.github.io/assets/banners/fb_sample_all_india_test.png",
      tag: targetUrl,
      data: { url: targetUrl || "/" }
    };

    try {
      const reg = swReg || (await navigator.serviceWorker.getRegistration("/"));
      if (reg && reg.showNotification) {
        await reg.showNotification(title, options);
        return;
      }
    } catch (_) {}

    try {
      const n = new Notification(title, options);
      n.onclick = () => {
        window.focus();
        window.location.href = targetUrl || "/";
      };
    } catch (_) {}
  }

  async function checkForNewContent(silentFirstRun) {
    if (!("Notification" in window) || Notification.permission !== "granted") return;

    // 1. Check Daily 50-MCQ Quiz freshness
    try {
      const qResp = await fetch("/assets/data/daily_quiz.json?t=" + Date.now());
      if (qResp.ok) {
        const qData = await qResp.json();
        const latestQuizDate = qData.date;
        const prevQuizDate = localStorage.getItem(LAST_QUIZ_KEY);
        if (latestQuizDate && prevQuizDate && latestQuizDate !== prevQuizDate) {
          await showLocalNotification(
            `Today's 50-MCQ Quiz is Live! (${qData.display_date})`,
            "50 fresh PSC, Railway & Police MCQs are ready. Test your score now!",
            "/#daily-quiz"
          );
        }
        if (latestQuizDate && (!prevQuizDate || !silentFirstRun || latestQuizDate !== prevQuizDate)) {
          localStorage.setItem(LAST_QUIZ_KEY, latestQuizDate);
        }
      }
    } catch (_) {}

    // 2. Check latest job post in sitemap.xml
    try {
      const sResp = await fetch("/sitemap.xml?t=" + Date.now());
      if (sResp.ok) {
        const xmlText = await sResp.text();
        const matches = [...xmlText.matchAll(/<loc>(https:\/\/karmasangbad\.github\.io\/20\d{2}\/[^<]+)<\/loc>/g)];
        if (matches.length > 0) {
          const latestUrl = matches[0][1];
          const prevUrl = localStorage.getItem(LAST_POST_KEY);
          if (prevUrl && latestUrl !== prevUrl) {
            await showLocalNotification(
              "New Govt Job / Scheme Notification!",
              "A new recruitment or government scheme update has been published on KarmaSangbad.",
              latestUrl
            );
          }
          if (!prevUrl || latestUrl !== prevUrl) {
            localStorage.setItem(LAST_POST_KEY, latestUrl);
          }
        }
      }
    } catch (_) {}
  }

  window.requestKarmaNotification = async function () {
    const popup = document.getElementById("ksNotifPopup");
    if (!("Notification" in window)) {
      if (popup) popup.classList.add("hidden");
      return;
    }

    try {
      const permission = await Notification.requestPermission();
      if (popup) popup.classList.add("hidden");

      if (permission === "granted") {
        await registerSW();
        await checkForNewContent(true);
        await showLocalNotification(
          "KarmaSangbad Alerts Enabled!",
          "You will now get notified about Daily 50-MCQ Quizzes & Govt Job updates.",
          "/#daily-quiz"
        );
      } else {
        localStorage.setItem(DISMISS_KEY, String(Date.now()));
      }
    } catch (err) {
      console.warn("[Notifications] Permission request error:", err);
      if (popup) popup.classList.add("hidden");
    }
  };

  window.dismissKarmaNotification = function () {
    const popup = document.getElementById("ksNotifPopup");
    if (popup) popup.classList.add("hidden");
    localStorage.setItem(DISMISS_KEY, String(Date.now()));
  };

  document.addEventListener("DOMContentLoaded", async () => {
    if (!("Notification" in window)) return;

    await registerSW();

    if (Notification.permission === "granted") {
      checkForNewContent(false);
      // Periodic background check while tab is open (every 15 mins)
      setInterval(() => checkForNewContent(false), 15 * 60 * 1000);
      return;
    }

    if (Notification.permission === "default") {
      const dismissedAt = parseInt(localStorage.getItem(DISMISS_KEY) || "0", 10);
      if (!dismissedAt || Date.now() - dismissedAt > DISMISS_TTL_MS) {
        setTimeout(() => {
          const popup = document.getElementById("ksNotifPopup");
          if (popup) popup.classList.remove("hidden");
        }, 2500);
      }
    }
  });
})();
