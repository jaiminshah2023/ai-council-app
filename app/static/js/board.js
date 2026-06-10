// Agenda Board: topic search, company/owner filter, live voting, export summary.

const topicSearch = document.getElementById("topicSearch");
const companyFilter = document.getElementById("companyFilter");
const ownerFilter = document.getElementById("ownerFilter");

function applyBoardFilters() {
  const q = (topicSearch?.value || "").toLowerCase();
  const company = companyFilter?.value || "";
  const owner = ownerFilter?.value || "";

  document.querySelectorAll(".card").forEach((card) => {
    const title = card.querySelector(".card-title").textContent.toLowerCase();
    const cardCompany = card.dataset.company || "";
    const cardOwner = card.dataset.owner || "";

    const matchesSearch = title.includes(q);
    const matchesCompany = !company || cardCompany === company;
    const matchesOwner = !owner || cardOwner === owner;

    card.style.display = matchesSearch && matchesCompany && matchesOwner ? "" : "none";
  });
}

topicSearch?.addEventListener("input", applyBoardFilters);
companyFilter?.addEventListener("change", applyBoardFilters);
ownerFilter?.addEventListener("change", applyBoardFilters);

// Live voting
document.querySelectorAll(".vote").forEach((el) => {
  el.addEventListener("click", async (e) => {
    e.stopPropagation();
    const id = el.dataset.id;
    try {
      const res = await fetch(`/api/agenda/${id}/vote`, { method: "POST" });
      if (!res.ok) throw new Error("Vote failed");
      const data = await res.json();
      el.querySelector(".vcount").textContent = data.votes;
      // Brief pulse animation
      el.classList.add("voted");
      setTimeout(() => el.classList.remove("voted"), 600);
    } catch (err) {
      console.error("Vote error:", err);
    }
  });
});

// Export Meeting Summary
async function exportSummary() {
  try {
    const res = await fetch("/api/agenda");
    const data = await res.json();
    const modal = document.getElementById("exportModal");
    const content = document.getElementById("summaryContent");

    const columns = ["Backlog", "Working", "Ready", "Scheduled"];
    let html = "";
    for (const col of columns) {
      const items = data[col] || [];
      if (!items.length) continue;
      html += `<div class="summary-section">
        <h4>${col} (${items.length})</h4>`;
      items.forEach(item => {
        html += `<div class="summary-item">
          <strong>${item.title}</strong>
          ${item.company ? ` — ${item.company}` : ""}
          <span style="float:right;color:var(--ink-soft);font-size:12px">👍 ${item.votes}</span>
        </div>`;
      });
      html += "</div>";
    }
    content.innerHTML = html || "<p>No agenda items found.</p>";
    modal.style.display = "flex";
  } catch (err) {
    console.error("Export error:", err);
  }
}

function copyToClipboard() {
  const text = document.getElementById("summaryContent").innerText;
  navigator.clipboard.writeText(text).then(() => {
    const btn = event.target;
    btn.textContent = "✓ Copied!";
    setTimeout(() => btn.textContent = "📋 Copy to Clipboard", 2000);
  });
}

function showVotingView() {
  // Sort all cards by vote count and highlight top 3
  const cards = [...document.querySelectorAll(".card")];
  cards.sort((a, b) => {
    const votesA = parseInt(a.querySelector(".vcount")?.textContent || "0");
    const votesB = parseInt(b.querySelector(".vcount")?.textContent || "0");
    return votesB - votesA;
  });
  cards.forEach((c, i) => {
    c.style.outline = i < 3 ? "2px solid #2563eb" : "";
    c.style.outlineOffset = "2px";
  });
  setTimeout(() => cards.forEach(c => { c.style.outline = ""; c.style.outlineOffset = ""; }), 3000);
}

// Close modal on overlay click
document.getElementById("exportModal")?.addEventListener("click", (e) => {
  if (e.target === e.currentTarget) e.currentTarget.style.display = "none";
});
