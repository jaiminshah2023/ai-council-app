// Expert Directory: name search, org/availability filters, alphabet filter, expertise tag filter, add expert form.

const nameSearch = document.getElementById("expertSearch");
const orgFilter = document.getElementById("orgFilter");
const availFilter = document.getElementById("availFilter");
const alphaItems = document.querySelectorAll(".alpha-item");
let activeLetter = "All";
let activeTag = "";

function applyFilters() {
  const q = (nameSearch?.value || "").toLowerCase();
  const org = orgFilter?.value || "All";
  const avail = availFilter?.value || "All";

  document.querySelectorAll(".expert-row").forEach((row) => {
    const name = row.dataset.name || "";
    const expertise = row.dataset.expertise || "";

    const matchesName = name.includes(q);
    const matchesOrg = org === "All" || row.dataset.org === org;
    const matchesAvail = avail === "All" || row.dataset.avail === avail;
    const matchesLetter =
      activeLetter === "All" ||
      name.replace(/^(dr\.?\s+)/, "").charAt(0).toUpperCase() === activeLetter;
    const matchesTag = !activeTag || expertise.includes(activeTag.toLowerCase());

    row.style.display =
      matchesName && matchesOrg && matchesAvail && matchesLetter && matchesTag ? "" : "none";
  });
}

nameSearch?.addEventListener("input", applyFilters);
orgFilter?.addEventListener("change", applyFilters);
availFilter?.addEventListener("change", applyFilters);

alphaItems.forEach((item) => {
  item.addEventListener("click", () => {
    alphaItems.forEach((i) => i.classList.remove("active"));
    item.classList.add("active");
    activeLetter = item.dataset.letter || item.textContent.trim();
    applyFilters();
  });
});

// Expertise tag filter (in sidebar)
document.querySelectorAll(".tag-filter").forEach((tag) => {
  tag.addEventListener("click", () => {
    if (activeTag === tag.dataset.tag) {
      activeTag = "";
      tag.classList.remove("active");
    } else {
      document.querySelectorAll(".tag-filter").forEach(t => t.classList.remove("active"));
      activeTag = tag.dataset.tag;
      tag.classList.add("active");
    }
    applyFilters();
  });
});

// Add Expert form submission
async function submitExpert() {
  const form = document.getElementById("addExpertForm");
  const data = Object.fromEntries(new FormData(form));

  if (!data.name || !data.title || !data.initials) {
    alert("Please fill in Name, Title, and Initials.");
    return;
  }

  try {
    const res = await fetch("/api/experts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error("Failed to add expert");
    document.getElementById("addExpertModal").style.display = "none";
    window.location.reload();
  } catch (err) {
    alert("Could not add expert. Please try again.");
    console.error(err);
  }
}

// Close modal on overlay click
document.getElementById("addExpertModal")?.addEventListener("click", (e) => {
  if (e.target === e.currentTarget) e.currentTarget.style.display = "none";
});
