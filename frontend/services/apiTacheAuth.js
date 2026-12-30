import { API_BASE_URL } from "./config.js";

const API_AUTH = `${API_BASE_URL}/auth/`;

async function extractErrorMessage(response) {
    try {
        const body = await response.json();
        if (typeof body?.detail === "string") return body.detail;
        if (Array.isArray(body?.detail) && body.detail[0]?.msg) {
            return body.detail[0].msg;
        }
    } catch {
        // Ignore un corps non JSON
    }
    return `Erreur HTTP ${response.status}`;
}

// POST - Créer un utilisateur
export async function createUser(newUser) {
    const response = await fetch(`${API_AUTH}register/`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(newUser),
    });
    if (!response.ok) {
        throw new Error(await extractErrorMessage(response));
    }
    return response.json();
}

// POST - Connexion et dépôt des cookies JWT HttpOnly
export async function login(infosConnexion) {
    const response = await fetch(`${API_AUTH}login/`, {
        method: "POST",
        credentials: "include",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(infosConnexion),
    });
    if (!response.ok) {
        throw new Error(await extractErrorMessage(response));
    }
    return response.json();
}

// POST - Rafraîchissement des cookies access et refresh
export async function refreshToken() {
    try {
        const response = await fetch(`${API_AUTH}refresh/`, {
            method: "POST",
            credentials: "include",
        });
        if (!response.ok) {
            return false;
        }
        await response.json();
        return true;
    } catch (error) {
        console.error("Échec du rafraîchissement de session :", error);
        return false;
    }
}

// POST - Déconnexion
export async function logout() {
    const response = await fetch(`${API_AUTH}logout/`, {
        method: "POST",
        credentials: "include",
    });
    if (!response.ok) {
        throw new Error(await extractErrorMessage(response));
    }
    return true;
}

// GET - Vérifie si l'utilisateur possède un access_token valide
export async function tokenOK() {
    try {
        const response = await fetch(`${API_AUTH}me/`, {
            method: "GET",
            credentials: "include",
        });
        return response.ok;
    } catch {
        return false;
    }
}
