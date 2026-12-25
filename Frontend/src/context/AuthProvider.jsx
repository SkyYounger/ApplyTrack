import { useState } from "react";
import { AuthContext } from "./AuthContext";
import { loginUser, getCurrentUser } from "../api/auth";

export default function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);

  async function login(email, password) {
    const response = await loginUser(email, password);

    const currentUser = await getCurrentUser(response.access_token);

    setToken(response.access_token);
    setUser(currentUser);
  }

  function logout() {
    setUser(null);
    setToken(null);
  }

  return (
    <AuthContext value={{ user, token, login, logout }}>{children}</AuthContext>
  );
}
