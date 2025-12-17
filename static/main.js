const loginForm = document.getElementById("loginForm");
const mainContent = document.getElementById("mainContent");
const passwordInput = document.getElementById("passwordInput");
const loginBtn = document.getElementById("loginBtn");
const loginError = document.getElementById("loginError");
const form = document.getElementById("giftForm");
const giftsContainer = document.getElementById("gifts");

async function checkAuth() {
    const response = await fetch('/gifts');
    return response.status !== 401;
}

async function initializeApp() {
    const isAuthed = await checkAuth();
    if (isAuthed) {
        loginForm.style.display = 'none';
        mainContent.style.display = 'block';
        loadGifts();
    } else {
        loginForm.style.display = 'block';
        mainContent.style.display = 'none';
    }
}

loginBtn.addEventListener("click", async () => {
    const password = passwordInput.value;
    const response = await fetch('/login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ password })
    });

    if (response.ok) {
        loginError.textContent = '';
        passwordInput.value = '';
        initializeApp();
    } else {
        loginError.textContent = 'Invalid password';
    }
});

passwordInput.addEventListener("keypress", (e) => {
    if (e.key === 'Enter') {
        loginBtn.click();
    }
});

async function loadGifts() {
    const response = await fetch('/gifts');
    const gifts = await response.json();

    giftsContainer.innerHTML = '';
    gifts.forEach(gift => {
        const item = document.createElement("p");
        item.textContent = `Gift for ${gift.name}: ${gift.gift}`;
        giftsContainer.appendChild(item);
    });
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const name = form.elements.name.value;
    const gift = form.elements.gift.value;

    await fetch('/gifts', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ name, gift })
    });

    form.reset();
    await loadGifts();
});

initializeApp();
