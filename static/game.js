const box = document.getElementById("box");
const next = document.getElementById("next");
let pages = box ? [...box.querySelectorAll(".page")] : [];
let i = 0;

function lockSpots() {
    document.querySelectorAll(".spot").forEach(spot => spot.disabled = !box.hidden);
}

function show() {
    pages.forEach((p, n) => p.hidden = n !== i);
    // No arrow on a last page that has a menu
    next.hidden = i === pages.length - 1 && "menu" in box.dataset;
    lockSpots();
}

if (box) {
    show();
    next.onclick = () => {
        if (i < pages.length - 1) { i++; show(); }
        else if (box.dataset.next) location.href = box.dataset.next;
        else { box.hidden = true; lockSpots(); }
    };
}

document.querySelectorAll(".spot").forEach(spot => spot.onclick = async () => {
    if (!box.hidden) return;
    let text = "Something went wrong.";
    try {
        const reply = await fetch("/clue", { method: "POST", body: new URLSearchParams({ option: spot.value }) });
        if (reply.ok) text = (await reply.json()).text;
    } catch (error) { console.error(error); }
    const p = document.createElement("p");
    p.className = "page";
    p.textContent = text;
    pages.forEach(old => old.remove());
    box.prepend(p);
    pages = [p];
    i = 0;
    box.hidden = false;
    show();
});

const toggle = document.getElementById("info-toggle");
if (toggle) {
    const info = document.getElementById("info");
    toggle.onclick = () => info.hidden = false;
    document.getElementById("info-close").onclick = () => info.hidden = true;
}
