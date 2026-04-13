import { createContext, useContext, useState, useEffect, type ReactNode } from 'react';
import client from '../api/client';

interface User {
  user_id: string;
  email: string;
  name: string;
  is_demo: boolean;
}

interface AuthContextType {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (token: string) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(localStorage.getItem('auth_token'));
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (token) {
      fetchUser();
    } else {
      // In demo mode, auto-fetch a demo token
      fetchDemoToken();
    }
  }, []);

  async function fetchUser() {
    try {
      const { data } = await client.get<User>('/api/auth/me');
      setUser(data);
    } catch (err) {
      // Token might be expired
      localStorage.removeItem('auth_token');
      setToken(null);
      // Try demo token
      await fetchDemoToken();
    } finally {
      setIsLoading(false);
    }
  }

  async function fetchDemoToken() {
    try {
      const { data } = await client.get<{ token: string; user: any }>('/api/auth/demo-token');
      localStorage.setItem('auth_token', data.token);
      setToken(data.token);
      setUser({
        user_id: data.user.user_id,
        email: data.user.email,
        name: data.user.name,
        is_demo: true,
      });
    } catch {
      // Demo mode might not be enabled
    } finally {
      setIsLoading(false);
    }
  }

  function login(newToken: string) {
    localStorage.setItem('auth_token', newToken);
    setToken(newToken);
    fetchUser();
  }

  function logout() {
    localStorage.removeItem('auth_token');
    setToken(null);
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{
      user,
      token,
      isAuthenticated: !!user,
      isLoading,
      login,
      logout,
    }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
