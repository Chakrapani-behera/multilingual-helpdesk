export interface User {
  id: number;
  name: string;
  email: string;
  role: string;
  is_active: boolean;
}

export interface UserCreate {
  name: string;
  email: string;
  password: string;
  role?: string;
}

export interface UserUpdate {
  name?: string | null;
  email?: string | null;
}

export interface UserProfileUpdate {
  name?: string | null;
  email?: string | null;
}