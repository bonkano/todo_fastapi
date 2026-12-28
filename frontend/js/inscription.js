import { createUser } from "../services/apiTacheAuth.js";

let lienInscription = document.getElementById("inscription")

lienInscription.addEventListener('click', async (e) => {
    e.preventDefault();
    let password = document.getElementById("password").value;
    let confPassword = document.getElementById("confpasse").value;
    if (password == confPassword) {
        const newUser = {
            login: document.getElementById("login").value,
            email: document.getElementById("email").value,
            password: password
        };
        const data = await createUser(newUser);
        window.location.href = "index.html?newUser=" + data.login;
    } else {
        console.log("Les mots de passes " + password + " et " + confPassword + " ne concordent pas - inscription annulée");
    }
});