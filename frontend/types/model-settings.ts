export type AIProvider = "groq" | "openrouter" | "nvidia_nim";

export interface ModelEndpointUpdate {
  provider: AIProvider;
  model_name: string;
  base_url: string | null;
  api_key?: string;
}

export interface ModelEndpointResponse {
  id: number;
  provider: string;
  model_name: string;
  base_url: string | null;
  api_key_configured: boolean;
  is_active: boolean;
}

export interface ModelConnectionTestResponse {
  success: boolean;
  model: string;
  message: string;
}