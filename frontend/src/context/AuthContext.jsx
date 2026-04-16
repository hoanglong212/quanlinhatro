import { createContext, useContext, useEffect, useState } from "react";

import { getProfile, loginUser, registerUser } from "../api/client";

const TOKEN_STORAGE_KEY = "troly_token";
const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_STORAGE_KEY));
  const [user, setUser] = useState(null);
  const [isBootstrapping, setIsBootstrapping] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    let ignore = false;

    async function hydrateSession() {
      if (!token) {
        setUser(null);
        setIsBootstrapping(false);
        return;
      }

      try {
        const profile = await getProfile(token);
        if (!ignore) {
          setUser(profile);
        }
      } catch {
        if (!ignore) {
          localStorage.removeItem(TOKEN_STORAGE_KEY);
          setToken(null);
          setUser(null);
        }
      } finally {
        if (!ignore) {
          setIsBootstrapping(false);
        }
      }
    }

    hydrateSession();

    return () => {
      ignore = true;
    };
  }, [token]);

  function persistSession(nextToken, nextUser) {
    localStorage.setItem(TOKEN_STORAGE_KEY, nextToken);
    setToken(nextToken);
    setUser(nextUser);
  }

  async function login(credentials) {
    setIsSubmitting(true);
    try {
      const response = await loginUser(credentials);
      persistSession(response.access_token, response.user);
      return response.user;
    } finally {
      setIsSubmitting(false);
    }
  }

  async function register(formData) {
    setIsSubmitting(true);
    try {
      await registerUser(formData);
      const response = await loginUser({
        email: formData.email,
        password: formData.password,
      });
      persistSession(response.access_token, response.user);
      return response.user;
    } finally {
      setIsSubmitting(false);
    }
  }

  function logout() {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
    setToken(null);
    setUser(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isBootstrapping,
        isSubmitting,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider.");
  }

  return context;
}

