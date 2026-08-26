import { useState } from "react";
import { login, saveToken } from "../services/api";

function Login({ onLogin }) {
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    async function handleLogin(event) {
        event.preventDefault();

        if (!username.trim() || !password.trim()) {
            setError("Please enter username and password");
            return;
        }

        try {
            setLoading(true);
            setError("");

            const data = await login(username, password);

            saveToken(data.access_token);

            onLogin();
        } catch (error) {
            console.error(error);
            setError("Invalid username or password");
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="login-page">
            <form
                className="login-card"
                onSubmit={handleLogin}
            >
                <h1>PyRedisX</h1>

                <p>Sign in to manage your database</p>

                <label>Username</label>

                <input
                    type="text"
                    value={username}
                    onChange={(event) =>
                        setUsername(event.target.value)
                    }
                    placeholder="admin"
                />

                <label>Password</label>

                <input
                    type="password"
                    value={password}
                    onChange={(event) =>
                        setPassword(event.target.value)
                    }
                    placeholder="Enter password"
                />

                {error && (
                    <p className="error-message">
                        {error}
                    </p>
                )}

                <button
                    type="submit"
                    disabled={loading}
                >
                    {loading ? "Signing In..." : "Sign In"}
                </button>
            </form>
        </div>
    );
}

export default Login;