import { useState } from "react";
import { getKey } from "../services/api";


function KeyExplorer() {

    const [key, setKey] = useState("");
    const [value, setValue] = useState(null);
    const [error, setError] = useState("");


    async function handleSearch() {

        if (!key.trim()) {
            setError("Please enter a key");
            return;
        }

        try {
            setError("");

            const data = await getKey(key);

            setValue(data.value);

        } catch (error) {
            setError("Failed to fetch key");
        }
    }


    return (
        <div className="panel">

            <h2>Key Explorer</h2>
            <p className="panel-description">
                Search for a key stored in PyRedisX
            </p>

            <div className="input-row">

                <input
                    type="text"
                    placeholder="Enter key..."
                    value={key}
                    onChange={(event) => setKey(event.target.value)}
                />

                <button onClick={handleSearch}>
                    Search
                </button>

            </div>

            {error && (
                <p className="error-message">{error}</p>
            )}

            {value !== null && (
                <div className="result-box">
                    <span>Value</span>
                    <strong>{value}</strong>
                </div>
            )}

        </div>
    );
}

export default KeyExplorer;