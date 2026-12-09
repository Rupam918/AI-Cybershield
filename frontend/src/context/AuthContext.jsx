import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { api, tokenStore } from '../api/client';

const Ctx = createContext(null);
export const useAuth = () => useContext(Ctx);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const logout = useCallback(() => { tokenStore.clear(); setUser(null); }, []);
  const start = useCallback((session) => { tokenStore.set(session.token); setUser(session.user); return session.user; }, []);

  useEffect(() => {
    const onUnauthorized = () => logout();
    window.addEventListener('cs-unauthorized', onUnauthorized);
    if (tokenStore.get()) api.me().then(setUser).catch(() => tokenStore.clear()).finally(() => setLoading(false));
    else setLoading(false);
    return () => window.removeEventListener('cs-unauthorized', onUnauthorized);
  }, [logout]);

  const value = {
    user, loading, logout,
    login: async (email, password) => start(await api.login({ email, password })),
    register: async (name, email, password) => start(await api.register({ name, email, password })),
    demo: async () => start(await api.demo()),
  };
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}
