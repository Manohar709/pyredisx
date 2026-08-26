import { useState } from "react";
import { executeCommand } from "../services/api";


function CommandPanel() {

    const [command, setCommand] = useState("SET");
    const [keyName, setKeyName] = useState("");
    const [argument, setArgument] = useState("");

    const [result, setResult] = useState(null);
    const [error, setError] = useState("");


    const commandsWithArgument = [
        "SET",
        "LPUSH",
        "RPUSH",
        "SADD",
        "SISMEMBER",
        "EXPIRE"
    ];


    async function handleExecute() {

        if (!keyName.trim()) {
            setError("Please enter a key");
            return;
        }

        let args = [keyName];

        if (commandsWithArgument.includes(command)) {

            if (!argument.trim()) {
                setError("Please enter the required argument");
                return;
            }

            args.push(argument);
        }

        try {

            setError("");
            setResult(null);

            const data = await executeCommand(
                command,
                args
            );

            if (data.success === false) {
                setError(data.error);
                return;
            }

            setResult(data.result);

        } catch (error) {

            setError("Failed to execute command");

        }
    }


    return (
        <div className="panel">

            <h2>Redis Operations</h2>

            <p className="panel-description">
                Execute commands on your PyRedisX server
            </p>


            <div className="command-form">

                <label>Command</label>

                <select
                    value={command}
                    onChange={(event) => {
                        setCommand(event.target.value);
                        setResult(null);
                        setError("");
                        setArgument("");
                    }}
                >

                    <option value="SET">SET</option>
                    <option value="GET">GET</option>
                    <option value="DEL">DEL</option>
                    <option value="INCR">INCR</option>

                    <option value="LPUSH">LPUSH</option>
                    <option value="RPUSH">RPUSH</option>
                    <option value="LPOP">LPOP</option>
                    <option value="RPOP">RPOP</option>

                    <option value="SADD">SADD</option>
                    <option value="SISMEMBER">SISMEMBER</option>

                    <option value="EXPIRE">EXPIRE</option>

                </select>


                <label>Key</label>

                <input
                    type="text"
                    placeholder="Enter key"
                    value={keyName}
                    onChange={(event) =>
                        setKeyName(event.target.value)
                    }
                />


                {commandsWithArgument.includes(command) && (
                    <>
                        <label>
                            {command === "EXPIRE"
                                ? "Seconds"
                                : "Value / Argument"}
                        </label>

                        <input
                            type="text"
                            placeholder={
                                command === "EXPIRE"
                                    ? "Enter seconds"
                                    : "Enter value"
                            }
                            value={argument}
                            onChange={(event) =>
                                setArgument(event.target.value)
                            }
                        />
                    </>
                )}


                <button onClick={handleExecute}>
                    Execute
                </button>

            </div>


            {error && (
                <p className="error-message">
                    {error}
                </p>
            )}


            {result !== null && (
                <div className="result-box">
                    <span>Result</span>
                    <strong>{String(result)}</strong>
                </div>
            )}

        </div>
    );
}


export default CommandPanel;