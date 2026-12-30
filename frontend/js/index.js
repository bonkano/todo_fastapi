import { donneTaches, supprimer } from "../services/apiTache.js";
import { login, logout, tokenOK } from "../services/apiTacheAuth.js";

const STATUS_CLASS_MAP = {
    "A faire": "badge-todo",
    "En Cours": "badge-progress",
    "Terminée": "badge-done",
};

function afficherMessage(message, type = "info") {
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

function genererinfo() {
    const searchParams = new URL(document.location).searchParams;

    if (searchParams.has("modifier")) {
        afficherMessage(`La tâche ${searchParams.get("modifier")} a été modifiée avec succès.`, "success");
    } else if (searchParams.has("annulerModifier")) {
        afficherMessage(`La tâche ${searchParams.get("annulerModifier")} n'a pas été modifiée.`, "warning");
    } else if (searchParams.has("ajouter")) {
        afficherMessage(`La tâche ${searchParams.get("ajouter")} a été ajoutée avec succès.`, "success");
    } else if (searchParams.has("annulerAjouter")) {
        afficherMessage("Aucune tâche n'a été ajoutée, création annulée.", "warning");
    } else if (searchParams.has("supprimerTache")) {
        afficherMessage(`La tâche ${searchParams.get("supprimerTache")} a été supprimée avec succès.`, "success");
    } else if (searchParams.has("newUser")) {
        afficherMessage(`Compte "${searchParams.get("newUser")}" créé avec succès. Vous pouvez vous connecter.`, "success");
    } else {
        afficherMessage("");
    }
}

function formatDate(dateStr) {
    if (!dateStr) return "—";
    const parsed = new Date(`${dateStr}T00:00:00`);
    if (Number.isNaN(parsed.getTime())) return dateStr;
    return parsed.toLocaleDateString("fr-FR", {
        day: "2-digit",
        month: "short",
        year: "numeric",
    });
}

function renderStats(dataTaches) {
    const stats = document.getElementById("stats");
    if (!stats) return;

    const total = dataTaches.length;
    const aFaire = dataTaches.filter((t) => t.etat === "A faire").length;
    const enCours = dataTaches.filter((t) => t.etat === "En Cours").length;
    const terminees = dataTaches.filter((t) => t.etat === "Terminée").length;

    const items = [
        { label: "Total", value: total, tone: "total" },
        { label: "À faire", value: aFaire, tone: "todo" },
        { label: "En cours", value: enCours, tone: "progress" },
        { label: "Terminées", value: terminees, tone: "done" },
    ];

    stats.replaceChildren(
        ...items.map(({ label, value, tone }) => {
            const card = document.createElement("div");
            card.className = `stat-card stat-${tone}`;

            const num = document.createElement("span");
            num.className = "stat-value";
            num.textContent = String(value);

            const lbl = document.createElement("span");
            lbl.className = "stat-label";
            lbl.textContent = label;

            card.append(num, lbl);
            return card;
        })
    );
}

function createEmptyState() {
    const wrapper = document.createElement("div");
    wrapper.className = "empty-state";

    const title = document.createElement("p");
    title.className = "empty-title";
    title.textContent = "Aucune tâche pour le moment";

    const subtitle = document.createElement("p");
    subtitle.className = "empty-subtitle";
    subtitle.textContent = "Créez votre première tâche pour commencer à organiser votre journée.";

    wrapper.append(title, subtitle);
    return wrapper;
}

function createTaskRow(dataElement) {
    const row = document.createElement("tr");

    // Titre & description
    const titreCell = document.createElement("td");
    titreCell.className = "task-title-cell";

    const titreText = document.createElement("span");
    titreText.className = "task-title";
    titreText.textContent = dataElement.titre;
    titreCell.appendChild(titreText);

    if (dataElement.description) {
        const descText = document.createElement("span");
        descText.className = "task-desc";
        descText.textContent = dataElement.description;
        titreCell.appendChild(descText);
    }

    // État
    const etatCell = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = `badge ${STATUS_CLASS_MAP[dataElement.etat] || "badge-todo"}`;
    badge.textContent = dataElement.etat || "A faire";
    etatCell.appendChild(badge);

    // Échéance
    const dateCell = document.createElement("td");
    dateCell.className = "task-date";
    dateCell.textContent = formatDate(dataElement.dateEch);

    // Actions
    const actionsCell = document.createElement("td");
    actionsCell.className = "task-actions-cell";

    const modifierLien = document.createElement("a");
    modifierLien.className = "btn btn-ghost btn-sm";
    modifierLien.href = `detail.html?tache=${encodeURIComponent(dataElement.id)}`;
    modifierLien.textContent = "Modifier";

    const supprimerLien = document.createElement("a");
    supprimerLien.className = "btn btn-danger-ghost btn-sm LienSuppression";
    supprimerLien.href = `index.html?supprimerTache=${encodeURIComponent(dataElement.id)}`;
    supprimerLien.id = `Suppr${dataElement.id}`;
    supprimerLien.textContent = "Supprimer";
    supprimerLien.addEventListener("click", async (e) => {
        e.preventDefault();
        try {
            const data = await supprimer(dataElement.id);
            window.location.href = `index.html?supprimerTache=${encodeURIComponent(data.id)}`;
        } catch (error) {
            afficherMessage(error.message || "Impossible de supprimer la tâche.", "error");
        }
    });

    actionsCell.append(modifierLien, supprimerLien);
    row.append(titreCell, etatCell, dateCell, actionsCell);
    return row;
}

async function genererListe() {
    document.getElementById("connexion").hidden = true;
    document.getElementById("contenu").hidden = false;

    const navLogout = document.getElementById("navLogout");
    if (navLogout) navLogout.hidden = false;

    const taches = document.getElementById("taches");
    taches.replaceChildren();

    const dataTaches = await donneTaches();
    if (!dataTaches) {
        afficherMessage("Impossible de charger les tâches. Vérifiez que l'API est démarrée.", "error");
        renderStats([]);
        return;
    }

    renderStats(dataTaches);

    if (dataTaches.length === 0) {
        taches.appendChild(createEmptyState());
        genererDeconnexion();
        return;
    }

    const tableWrapper = document.createElement("div");
    tableWrapper.className = "table-wrapper";

    const table = document.createElement("table");
    table.className = "task-table";

    const thead = document.createElement("thead");
    const headerRow = document.createElement("tr");
    for (const label of ["Tâche", "État", "Échéance", "Actions"]) {
        const th = document.createElement("th");
        th.textContent = label;
        headerRow.appendChild(th);
    }
    thead.appendChild(headerRow);

    const tbody = document.createElement("tbody");
    tbody.append(...dataTaches.map(createTaskRow));

    table.append(thead, tbody);
    tableWrapper.appendChild(table);
    taches.appendChild(tableWrapper);

    genererDeconnexion();
}

function genererDeconnexion() {
    const lienDeconnexion = document.getElementById("deconnexion");
    if (!lienDeconnexion || lienDeconnexion.dataset.bound === "true") return;

    lienDeconnexion.dataset.bound = "true";
    lienDeconnexion.addEventListener("click", async (e) => {
        e.preventDefault();
        try {
            await logout();
        } catch (error) {
            console.error("Erreur lors de la déconnexion :", error);
        } finally {
            window.location.href = "index.html";
        }
    });
}

function genererConnexion() {
    document.getElementById("contenu").hidden = true;
    document.getElementById("connexion").hidden = false;

    const form = document.getElementById("loginForm");
    const lienConnexion = document.getElementById("lienConnexion");

    const submitLogin = async (e) => {
        e.preventDefault();
        const loginInput = document.getElementById("login").value.trim();
        const passwordInput = document.getElementById("password").value;

        if (!loginInput || !passwordInput) {
            afficherMessage("Veuillez saisir votre login et votre mot de passe.", "warning");
            return;
        }

        try {
            await login({ login: loginInput, password: passwordInput });
            window.location.href = "index.html";
        } catch (error) {
            afficherMessage(
                error.message === "Invalid credentials"
                    ? "Identifiant ou mot de passe incorrect."
                    : error.message || "Erreur de connexion.",
                "error"
            );
        }
    };

    lienConnexion.addEventListener("click", submitLogin);
    if (form) form.addEventListener("submit", submitLogin);
}

genererinfo();
if (await tokenOK()) {
    await genererListe();
} else {
    genererConnexion();
}
