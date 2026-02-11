/* ===============================
   GLOBAL STATE
================================ */

let biomassChart = null;

/* ===============================
   FEEDING STATUS
================================ */

async function updateStatus() {
    const res = await fetch("/api/status");
    const status = await res.json();

    const decisionEl = document.getElementById("decision");
    const startBtn = document.getElementById("startBtn");
    const stopBtn = document.getElementById("stopBtn");
    const sessionTime = document.getElementById("session-time");

    if (status.feeding_active) {
        decisionEl.textContent = "FEEDING";
        decisionEl.style.color = "#0e7c66";
        startBtn.disabled = true;
        stopBtn.disabled = false;
        sessionTime.textContent = "Started at " + status.feeding_start_time;
    } else {
        decisionEl.textContent = "IDLE";
        decisionEl.style.color = "#6b7280";
        startBtn.disabled = false;
        stopBtn.disabled = true;
        sessionTime.textContent = "Not feeding";
    }
}


/* ===============================
   LATEST METRICS (RBP BAR)
================================ */

async function loadLatest() {
    const res = await fetch("/api/latest");
    const data = await res.json();
    if (!data || data.avg_rbp === undefined) return;

    const rbpBar = document.getElementById("rbp-bar");
    const rbpValue = document.getElementById("rbp-value");

    const percent = Math.min((data.avg_rbp / 20) * 100, 100);
    rbpBar.style.width = percent + "%";
    rbpValue.textContent = "RBP: " + data.avg_rbp.toFixed(2);
}

/* ===============================
   BIOMASS TREND (CHART)
================================ */

async function loadBiomassTrend() {
    const res = await fetch("/api/biomass-trend");
    const data = await res.json();

    if (!data) return;

    const labels = data.map(d => d.date);
    const values = data.map(d => d.rbi);

    const ctx = document.getElementById("biomassChart");
    if (!ctx) return;

    const chartCtx = ctx.getContext("2d");

    if (biomassChart) {
        biomassChart.data.labels = labels;
        biomassChart.data.datasets[0].data = values;
        biomassChart.update();
        return;
    }

    biomassChart = new Chart(chartCtx, {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                data: values,
                borderColor: "#0e7c66",
                backgroundColor: "rgba(14,124,102,0.15)",
                fill: true,
                tension: 0.35,
                pointRadius: 4
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    min: 0,
                    max: 100,
                    ticks: { stepSize: 20 }
                }
            }
        }
    });
}

/* ===============================
   FEED RECOMMENDATION
================================ */

async function loadFeedRecommendation() {
    const res = await fetch("/api/feed-recommendation");
    const data = await res.json();
    if (!data || !data.action) return;

    const actionEl = document.getElementById("feed-reco");
    const amountEl = document.getElementById("feed-amount");
    const confEl = document.getElementById("feed-confidence");

    actionEl.textContent = data.action;

    if (data.feed_grams > 0) {
        amountEl.textContent = `Add approximately ${data.feed_grams} g`;
    } else {
        amountEl.textContent = "Estimated feed: 0 g";
    }

    confEl.textContent = data.message;

    if (data.action.includes("STOP")) {
        actionEl.style.color = "#dc2626";
    } else if (data.action.includes("HOLD")) {
        actionEl.style.color = "#9a6b00";
    } else {
        actionEl.style.color = "#065f46";
    }

    actionEl.classList.remove("bump");
    void actionEl.offsetWidth;
    actionEl.classList.add("bump");
}

/* ===============================
   SESSION SUMMARY
================================ */

async function handleSessionStop() {
    const res = await fetch("/api/latest");
    const latest = await res.json();
    if (!latest) return;

    document.getElementById("sum-duration").textContent = "Completed";
    document.getElementById("sum-feed").textContent = "—";
    document.getElementById("sum-rbp").textContent =
        latest.avg_rbp ? latest.avg_rbp.toFixed(2) : "--";

    let quality = "Moderate";
    if (latest.avg_rbp >= 14) quality = "Good";
    else if (latest.avg_rbp < 10) quality = "Poor";

    document.getElementById("sum-quality").textContent = quality;
    document.getElementById("session-summary").style.display = "block";
}

/* ===============================
   BUTTON ACTIONS
================================ */

document.getElementById("startBtn").onclick = async () => {
    await fetch("/api/start", { method: "POST" });
    updateStatus();
};

document.getElementById("stopBtn").onclick = async () => {
    await fetch("/api/stop", { method: "POST" });
    updateStatus();
    handleSessionStop();
};

/* ===============================
   MAIN LOOP
================================ */

setInterval(() => {
    updateStatus();
    loadLatest();
    loadBiomassTrend();
    loadFeedRecommendation();
}, 2000);

// Initial load
updateStatus();
loadLatest();
loadBiomassTrend();
loadFeedRecommendation();