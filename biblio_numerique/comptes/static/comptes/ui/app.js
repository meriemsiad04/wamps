// Logique commune de la nouvelle interface : jetons JWT, appels API, rôles.
// Les jetons sont gardés dans localStorage : tout texte venant de l'API est donc
// inséré comme texte brut (jamais innerHTML) pour éviter le vol de jeton par XSS.

let COMPTE = null;   // compte connecté (null = visiteur)

const jetons = {
    get access() { return localStorage.getItem('access'); },
    get refresh() { return localStorage.getItem('refresh'); },
    enregistrer(data) {
        if (data.access) localStorage.setItem('access', data.access);
        if (data.refresh) localStorage.setItem('refresh', data.refresh);
    },
    effacer() {
        localStorage.removeItem('access');
        localStorage.removeItem('refresh');
    },
};

function envoyer(url, method, data) {
    const headers = { 'Content-Type': 'application/json' };
    // pas de jeton sur la connexion / le rafraîchissement : un jeton périmé les ferait échouer
    const anonyme = url.endsWith('/connexion/') || url.endsWith('/inscription/') || url.endsWith('/rafraichir/');
    if (jetons.access && !anonyme) headers.Authorization = 'Bearer ' + jetons.access;
    return fetch(url, { method, headers, body: data ? JSON.stringify(data) : undefined });
}

// Appel API ; si l'access token a expiré, on le renouvelle une fois puis on réessaie
async function api(url, method = 'GET', data = null) {
    let reponse = await envoyer(url, method, data);

    if (reponse.status === 401 && jetons.refresh && !url.endsWith('/connexion/')) {
        const renouvellement = await envoyer('/api/auth/rafraichir/', 'POST', { refresh: jetons.refresh });
        if (renouvellement.ok) jetons.enregistrer(await renouvellement.json());
        else jetons.effacer();                  // session terminée
        reponse = await envoyer(url, method, data);
    }

    if (reponse.status === 204) return null;
    const corps = await reponse.json().catch(() => null);
    if (!reponse.ok) {
        const erreur = new Error(texteErreur(corps) || 'Erreur ' + reponse.status);
        erreur.statut = reponse.status;
        throw erreur;
    }
    return corps;
}

// Transforme les erreurs de Django REST Framework en phrase lisible
function texteErreur(corps) {
    if (!corps) return '';
    if (corps.detail) return corps.detail;
    return Object.entries(corps)
        .map(([champ, messages]) => `${champ} : ${[].concat(messages).join(' ')}`)
        .join(' | ');
}

async function seConnecter(identifiants) {
    jetons.effacer();
    jetons.enregistrer(await api('/api/auth/connexion/', 'POST', identifiants));
}

// Affiche les éléments marqués data-role pour le rôle courant.
// Ce n'est que du confort : la vraie protection est dans les permissions de l'API.
function appliquerRole() {
    const role = COMPTE ? COMPTE.role : 'visiteur';
    document.querySelectorAll('[data-role]').forEach(el => {
        el.hidden = !el.dataset.role.split(' ').includes(role);
    });
    if (COMPTE) {
        document.getElementById('qui').textContent = `${COMPTE.username} (${COMPTE.role_libelle})`;
    }
}

// ----- Petits outils d'affichage -----
function formulaireEnObjet(form) {
    const data = Object.fromEntries(new FormData(form));
    form.querySelectorAll('input[type=checkbox]').forEach(c => { data[c.name] = c.checked; });
    return data;
}

function afficherMessage(texte, type = 'succes') {
    const zone = document.getElementById('message');
    zone.textContent = texte;
    zone.className = type;
}

// Exécute une action, affiche le résultat, puis recharge la liste
async function executer(action, succes, ensuite) {
    try {
        await action();
        afficherMessage(succes);
        await ensuite();
    } catch (err) {
        afficherMessage(err.message, 'erreur');
    }
}

function creerBouton(texte, auClic, classe = '') {
    const bouton = document.createElement('button');
    bouton.type = 'button';
    bouton.textContent = texte;
    bouton.className = classe;
    bouton.addEventListener('click', auClic);
    return bouton;
}

function creerBadge(texte, positif) {
    const badge = document.createElement('span');
    badge.textContent = texte;
    badge.className = 'badge ' + (positif ? 'ok' : 'non');
    return badge;
}

// colonnes(element) renvoie les cellules : texte, élément ou liste d'éléments
function remplirTableau(id, elements, nbColonnes, vide, colonnes) {
    const tbody = document.getElementById(id);
    tbody.replaceChildren();
    if (elements.length === 0) {
        const cellule = tbody.insertRow().insertCell();
        cellule.colSpan = nbColonnes;
        cellule.textContent = vide;
        return;
    }
    elements.forEach(element => {
        const ligne = tbody.insertRow();
        // append() traite les chaînes comme du texte brut
        colonnes(element).forEach(valeur => ligne.insertCell().append(...[].concat(valeur ?? '')));
    });
}

// Date locale au format AAAA-MM-JJ, dans n jours
function dateDans(jours) {
    const d = new Date();
    d.setDate(d.getDate() + jours);
    return d.toLocaleDateString('sv-SE');
}

// ----- Démarrage -----
document.getElementById('deconnexion').addEventListener('click', () => {
    jetons.effacer();
    location.href = '/connexion/';
});

// promesse résolue quand on sait qui est connecté ; les pages font pret.then(...)
const pret = (async () => {
    if (jetons.access) {
        try {
            COMPTE = await api('/api/auth/moi/');
        } catch (err) {
            if (err.statut === 401) jetons.effacer();
            else afficherMessage(err.message, 'erreur');
        }
    }
    const acces = document.body.dataset.acces;
    if (acces === 'connecte' && !COMPTE) location.replace('/connexion/');
    if (acces === 'invite' && COMPTE) location.replace('/');
    appliquerRole();
})();
