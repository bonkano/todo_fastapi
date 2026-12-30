import { createUser } from "../services/apiTacheAuth.js";

function afficherMessage(message, type = "error") {
    const info = document.getElementById("info");
    if (!info) return;

    info.className = "alert";
    if (!message) {
        info.textContent = "";
        info.hidden = true;
        return;
    }
    info.textContent = message;
    info.classList.add(`alert-${type}`);
    info.hidden = false;
}

const form = document.getElementById("registerForm");
const lienInscription = document.getElementById("inscription");

const submitRegister = async (e) => {
    e.preventDefault();
    const login = document.getElementById("login").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const confPassword = document.getElementById("confpasse").value;

    if (!login || !email || !password || !confPassword) {
        afficherMessage("Veuillez remplir tous les champs.", "warning");
        return;
    }

    if (password !== confPassword) {
        afficherMessage("Les mots de passe ne correspondent pas.", "error");
        return;
    }

    try {
        const data = await createUser({ login, email, password });
        window.location.href = `index.html?newUser=${encodeURIComponent(data.login)}`;
    } catch (error) {
        afficherMessage(error.message || "Impossible de créer le compte.", "error");
    }
};

lienInscription.addEventListener("click", submitRegister);
if (form) form.addEventListener("submit", submitRegister);
