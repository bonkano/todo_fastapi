import { API_BASE_URL } from "./config.js";
import { refreshToken } from "./apiTacheAuth.js";

const API_BASE = `${API_BASE_URL}/taches/`;

async function apiFetch(path = "", options = {}, retry = false) {
    const headers = options.body
        ? { "Content-Type": "application/json", ...options.headers }
        : options.headers;

    const response = await fetch(`${API_BASE}${path}`, {
        ...options,
        headers,
        credentials: "include",
    });

    if (response.status === 401 && !retry) {
        const refreshed = await refreshToken();
        if (refreshed) {
            return apiFetch(path, options, true);
        }
    }

    if (!response.ok) {
        let message = `Erreur HTTP ! statut : ${response.status}`;
        try {
            const body = await response.json();
            if (typeof body?.detail === "string") {
                message = body.detail;
            }
        } catch {
            // Corps non JSON
        }
        throw new Error(message);
    }

    return response.json();
}

// GET - Toutes les tâches
export async function donneTaches() {
    try {
        return await apiFetch("", { method: "GET" });
    } catch (error) {
        console.error("Erreur lors du chargement des tâches :", error);
        return null;
    }
}

// GET - Tâche d'après son identifiant
export async function donneTacheDetail(id) {
    try {
        return await apiFetch(`${encodeURIComponent(id)}`, { method: "GET" });
    } catch (error) {
        console.error("Erreur lors du chargement de la tâche :", error);
        return null;
    }
}

// POST - Nouvelle tâche
export async function ajouter(nouvelleTache) {
    return apiFetch("", {
        method: "POST",
        body: JSON.stringify(nouvelleTache),
    });
}

// PUT - Modification d'une tâche
export async function miseAjour(id, modifTache) {
    return apiFetch(`${encodeURIComponent(id)}`, {
        method: "PUT",
        body: JSON.stringify(modifTache),
    });
}

// DELETE - Suppression d'une tâche
export async function supprimer(id) {
    return apiFetch(`${encodeURIComponent(id)}`, {
        method: "DELETE",
    });
}
