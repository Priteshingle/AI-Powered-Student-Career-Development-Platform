
import { useState } from "react";
import Login from "./components/auth/login";
import Register from "./components/auth/Register";
import Dashboard from "./components/layout/Dashboard";
import "./App.css";



function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(
    Boolean(localStorage.getItem("access_token"))
  );

  const [showRegister, setShowRegister] = useState(false);

  function handleLoginSuccess() {
    setIsLoggedIn(true);
  }

  function handleLogout() {
    localStorage.removeItem("access_token");
    setIsLoggedIn(false);
    setShowRegister(false);
  }

  if (!isLoggedIn) {
    return showRegister ? (
      <Register onSwitch={() => setShowRegister(false)} />
    ) : (
      <Login
        onLoginSuccess={handleLoginSuccess}
        onSwitch={() => setShowRegister(true)}
      />
    );
  }

  return <Dashboard onLogout={handleLogout} />;
}

export default App;
