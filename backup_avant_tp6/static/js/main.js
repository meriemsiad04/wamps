// Fonctions communes pour appeler l'API REST

// Récupère le jeton CSRF dans les cookies (nécessaire pour POST/PUT/DELETE)
function getCookie(name) {
    const match = document.cookie.match(new RegExp('(^|;\\s*)' + name + '=([^;]*)'));
    return match ? decodeURIComponent(match[2]) : null;
}

// Envoie une requête à l'API et renvoie le JSON (ou null pour DELETE)
async function api(url, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken'),
        },
    };
    if (data) {
        options.body = JSON.stringify(data);
    }
    const response = await fetch(url, options);
    if (!response.ok) {
        const erreur = await response.text();
        throw new Error('Erreur ' + response.status + ' : ' + erreur);
    }
    return response.status === 204 ? null : response.json();
}

// Transforme un formulaire HTML en objet JavaScript
function formToObject(form) {
    const data = {};
    new FormData(form).forEach((value, key) => { data[key] = value; });
    form.querySelectorAll('input[type=checkbox]').forEach(cb => { data[cb.name] = cb.checked; });
    return data;
}

// Affiche un message en haut de la page
function afficherMessage(texte, type = 'succes') {
    const zone = document.getElementById('message');
    zone.textContent = texte;
    zone.className = 'message ' + type;
    setTimeout(() => { zone.className = 'message'; zone.textContent = ''; }, 4000);
}

// Affiche / cache un élément
function basculer(id) {
    document.getElementById(id).classList.toggle('cache');
}
