import { useEffect, useState } from "react";

import Header from "./components/Header";
import MetricCard from "./components/MetricCard";
import KeyExplorer from "./components/KeyExplorer";
import CommandPanel from "./components/CommandPanel";
import Login from "./components/Login";

import {
    getMetrics,
    getHealth,
    getToken,
    removeToken
} from "./services/api";

import "./App.css";


function App() {

    // ==========================================
    // AUTHENTICATION
    // ==========================================

    const [authenticated, setAuthenticated] = useState(
        Boolean(getToken())
    );


    // ==========================================
    // DASHBOARD STATE
    // ==========================================

    const [metrics, setMetrics] = useState({
        connected_clients: 0,
        total_commands: 0,
        keys: 0,
        uptime_seconds: 0
    });

    const [online, setOnline] = useState(false);


    // ==========================================
    // LOGOUT
    // ==========================================

    function handleLogout() {

        // Delete JWT from browser
        removeToken();

        // Tell React that user is logged out
        setAuthenticated(false);

        // Reset dashboard state
        setMetrics({
            connected_clients: 0,
            total_commands: 0,
            keys: 0,
            uptime_seconds: 0
        });

        setOnline(false);
    }


    // ==========================================
    // LOAD METRICS + HEALTH
    // ==========================================

    useEffect(() => {

        // Don't call protected endpoints
        // when user isn't logged in
        if (!authenticated) {
            return;
        }


        async function loadMetrics() {

            try {

                const data = await getMetrics();

                setMetrics(data);

            } catch (error) {

                console.error(
                    "Failed to load metrics:",
                    error
                );

            }
        }


        async function checkHealth() {

            try {

                const data = await getHealth();

                setOnline(
                    data.status === "online"
                );

            } catch (error) {

                setOnline(false);

            }
        }


        // Load immediately
        loadMetrics();
        checkHealth();


        // Refresh every 5 seconds
        const interval = setInterval(() => {

            loadMetrics();
            checkHealth();

        }, 5000);


        // Cleanup timer
        return () => clearInterval(interval);

    }, [authenticated]);


    // ==========================================
    // LOGIN PAGE
    // ==========================================

    if (!authenticated) {

        return (
            <Login
                onLogin={() =>
                    setAuthenticated(true)
                }
            />
        );
    }


    // ==========================================
    // DASHBOARD
    // ==========================================

    return (
        <div className="app">

            <Header
                online={online}
                onLogout={handleLogout}
            />

            <main className="dashboard">

                <div className="metrics-grid">

                    <MetricCard
                        title="Connected Clients"
                        value={metrics.connected_clients}
                    />

                    <MetricCard
                        title="Total Commands"
                        value={metrics.total_commands}
                    />

                    <MetricCard
                        title="Keys"
                        value={metrics.keys}
                    />

                    <MetricCard
                        title="Uptime"
                        value={`${metrics.uptime_seconds}s`}
                    />

                </div>


                <KeyExplorer />

                <CommandPanel />

            </main>

        </div>
    );
}


export default App;