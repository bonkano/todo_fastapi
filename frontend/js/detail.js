import { ajouter, donneTacheDetail, miseAjour } from "../services/apiTache.js";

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

function lireFormulaire() {
    return {
        titre: document.getElementById("titre").value.trim(),
        description: document.getElementById("description").value.trim(),
        etat: document.getElementById("etat").value,
        dateEch: document.getElementById("dateEch").value,
    };
}

function validerFormulaire(tache) {
    if (!tache.titre || !tache.description || !tache.etat || !tache.dateEch) {
        afficherMessage("Veuillez renseigner tous les champs avant d'enregistrer.", "warning");
        return false;
    }
    return true;
}

function creerLien(id, texte, href, classe) {
    const lien = document.createElement("a");
    lien.id = id;
    lien.textContent = texte;
    lien.href = href;
    lien.className = classe;
    return lien;
}

async function genererDetailModification(idTache) {
    document.getElementById("titreH1").textContent = "Modifier une tâche";
    document.title = "Modifier une tâche";

    const tacheJSON = await donneTacheDetail(idTache);
    if (!tacheJSON) {
        afficherMessage("Impossible de charger cette tâche (vérifiez votre connexion).", "error");
        return;
    }

    document.getElementById("titre").value = tacheJSON.titre ?? "";
    document.getElementById("description").value = tacheJSON.description ?? "";
    document.getElementById("etat").value = tacheJSON.etat ?? "";
    document.getElementById("dateEch").value = tacheJSON.dateEch ?? "";

    const actions = document.getElementById("actions");
    const lienModifier = creerLien(
        "lienModifier",
        "Enregistrer les modifications",
        `index.html?modifier=${encodeURIComponent(idTache)}`,
        "btn btn-primary"
    );
    const lienAnnuler = creerLien(
        "lienAnnulerModification",
        "Annuler",
        `index.html?annulerModifier=${encodeURIComponent(idTache)}`,
        "btn btn-secondary"
    );

    const submitEdit = async (e) => {
        e.preventDefault();
        const modifTache = lireFormulaire();
        if (!validerFormulaire(modifTache)) return;

        try {
            const data = await miseAjour(idTache, modifTache);
            window.location.href = `index.html?modifier=${encodeURIComponent(data.id)}`;
        } catch (error) {
            afficherMessage(error.message || "Erreur lors de la modification.", "error");
        }
    };

    lienModifier.addEventListener("click", submitEdit);
    const form = document.getElementById("taskForm");
    if (form) form.addEventListener("submit", submitEdit);

    actions.append(lienModifier, lienAnnuler);
}

function genererDetailAjout() {
    document.getElementById("titreH1").textContent = "Ajouter une nouvelle tâche";
    document.title = "Nouvelle tâche";

    const actions = document.getElementById("actions");
    const lienAjouter = creerLien(
        "lienAjouter",
        "Ajouter la tâche",
        "index.html?ajouter=1",
        "btn btn-primary"
    );
    const lienAnnuler = creerLien(
        "lienAnnulerAjouter",
        "Annuler",
        "index.html?annulerAjouter=1",
        "btn btn-secondary"
    );

    const submitCreate = async (e) => {
        e.preventDefault();
        const nouvelleTache = lireFormulaire();
        if (!validerFormulaire(nouvelleTache)) return;

        try {
            const data = await ajouter(nouvelleTache);
            window.location.href = `index.html?ajouter=${encodeURIComponent(data.id)}`;
        } catch (error) {
            afficherMessage(error.message || "Erreur lors de la création de la tâche.", "error");
        }
    };

    lienAjouter.addEventListener("click", submitCreate);
    const form = document.getElementById("taskForm");
    if (form) form.addEventListener("submit", submitCreate);

    actions.append(lienAjouter, lienAnnuler);
}

const searchParams = new URL(document.location).searchParams;
if (searchParams.has("tache")) {
    await genererDetailModification(searchParams.get("tache"));
} else {
    genererDetailAjout();
}
