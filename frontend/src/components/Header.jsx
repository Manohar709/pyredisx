function Header({ online, onLogout }) {
    return (
        <header className="header">

            <div>
                <h1>PyRedisX</h1>
                <p>In-memory database dashboard</p>
            </div>

            <div className="header-actions">

                <div className="server-status">

                    <span
                        className={
                            online
                                ? "status-dot online"
                                : "status-dot offline"
                        }
                    ></span>

                    {online
                        ? "Server Online"
                        : "Server Offline"}

                </div>

                <button
                    className="logout-button"
                    onClick={onLogout}
                >
                    Logout
                </button>

            </div>

        </header>
    );
}

export default Header;