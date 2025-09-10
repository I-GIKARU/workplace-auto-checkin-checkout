import { useState } from 'react';
import { ApiService } from '@/services/api';
import { LoginCredentials } from '@/models/types';

export const useAuth = () => {
  const [token, setToken] = useState<string>('');
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [loading, setLoading] = useState(false);

  const login = async (credentials: LoginCredentials) => {
    setLoading(true);
    try {
      const response = await ApiService.login(credentials);
      setToken(response.access_token);
      setIsLoggedIn(true);
      return true;
    } catch (error) {
      console.error('Login failed:', error);
      return false;
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    setToken('');
    setIsLoggedIn(false);
  };

  return { token, isLoggedIn, loading, login, logout };
};
