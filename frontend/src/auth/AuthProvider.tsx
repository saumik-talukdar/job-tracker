import {
  useCallback,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { fetchMe, loginUser, registerUser } from "../api/auth";
import { setUnauthorizedHandler } from "../api/client";
import type { User } from "../api/types";
import { AuthContext, type AuthState } from "./AuthContext";
import { clearToken, getToken, setToken } from "./token";

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  // If a token is stored we must ask the API who it belongs to before deciding
  // whether to show a protected page or the login page.
  const [loading, setLoading] = useState<boolean>(() => getToken() !== null);

  useEffect(() => {
    setUnauthorizedHandler(() => setUser(null));
    return () => setUnauthorizedHandler(null);
  }, []);

  useEffect(() => {
    if (!getToken()) return;
    let cancelled = false;
    fetchMe()
      .then((me) => {
        if (!cancelled) setUser(me);
      })
      .catch(() => undefined) // a 401 already cleared the token in the client
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const { access_token } = await loginUser(email, password);
    setToken(access_token);
    try {
      setUser(await fetchMe());
    } catch (error) {
      clearToken();
      throw error;
    }
  }, []);

  const register = useCallback(
    async (fullName: string, email: string, password: string) => {
      await registerUser({ email, password, full_name: fullName });
      await login(email, password);
    },
    [login],
  );

  const logout = useCallback(() => {
    clearToken();
    setUser(null);
  }, []);

  const value = useMemo<AuthState>(
    () => ({ user, loading, login, register, logout }),
    [user, loading, login, register, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}