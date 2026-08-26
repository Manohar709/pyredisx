const BASE_URL =
    import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
export function saveToken(token) {
    localStorage.setItem("pyredisx_token", token);
}

export function getToken() {
    return localStorage.getItem("pyredisx_token");
}

export function removeToken() {
    localStorage.removeItem("pyredisx_token");
}
export async function login(username, password) {
    const response = await fetch(`${BASE_URL}/login`, {
        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            username,
            password
        })
    });

    if (!response.ok) {
        throw new Error("Invalid username or password");
    }

    return response.json();
}
function authHeaders() {
    const token = getToken();

    return {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}`
    };
}
// Get server metrics
export async function getMetrics() {
    const response = await fetch(`${BASE_URL}/metrics`, {
        headers: authHeaders()
    });

    if (!response.ok) {
        throw new Error("Failed to fetch metrics");
    }

    return response.json();
}


// Get a key
export async function getKey(key) {
    const response = await fetch(
        `${BASE_URL}/keys/${encodeURIComponent(key)}`,
        {
            headers: authHeaders()
        }
    );

    if (!response.ok) {
        throw new Error("Failed to fetch key");
    }

    return response.json();
}


// Set / update a key
export async function setKey(key, value) {
    const response = await fetch(`${BASE_URL}/keys`, {
        method: "POST",

        headers: authHeaders(),

        body: JSON.stringify({
            key,
            value
        })
    });

    if (!response.ok) {
        throw new Error("Failed to save key");
    }

    return response.json();
}


// Delete a key
export async function deleteKey(key) {
    const response = await fetch(
        `${BASE_URL}/keys/${encodeURIComponent(key)}`,
        {
            method: "DELETE",
            headers: authHeaders()
        }
    );

    if (!response.ok) {
        throw new Error("Failed to delete key");
    }

    return response.json();
}

export async function executeCommand(command, args) {
    const response = await fetch(`${BASE_URL}/command`, {
        method: "POST",

        headers: authHeaders(),

        body: JSON.stringify({
            command,
            args
        })
    });

    if (!response.ok) {
        throw new Error("Command execution failed");
    }

    return response.json();
}

export async function getHealth() {
    const response = await fetch(`${BASE_URL}/health`);

    if (!response.ok) {
        throw new Error("Health check failed");
    }

    return response.json();
}