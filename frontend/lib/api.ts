/**
 * API client for Universal Data Copilot backend
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface QueryRequest {
  question: string;
  session_id?: string;
}

export interface Intent {
  entities: string[];
  metric: string | null;
  aggregation: string | null;
  dimensions: string[];
  filters: Array<{ field: string; operator: string; value: any }>;
  time_period: string | null;
  limit: number | null;
  sort_order: string;
}

export interface QueryResponse {
  question: string;
  intent: Intent;
  sql: string;
  explanation: string;
  results: Array<Record<string, any>>;
  row_count: number;
  execution_time_ms: number;
  confidence: number;
}

export interface HealthResponse {
  status: string;
  services: {
    api: string;
    snowflake: string;
  };
}

class APIClient {
  private baseURL: string;

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL;
  }

  /**
   * Check API health
   */
  async health(): Promise<HealthResponse> {
    const response = await fetch(`${this.baseURL}/health`);
    if (!response.ok) {
      throw new Error('Health check failed');
    }
    return response.json();
  }

  /**
   * Send a natural language query
   */
  async query(request: QueryRequest): Promise<QueryResponse> {
    // Get user's API key from localStorage
    const userApiKey = typeof window !== 'undefined' ? localStorage.getItem('openai_api_key') : null;

    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    };

    // Add API key to headers if user provided one
    if (userApiKey) {
      headers['X-OpenAI-API-Key'] = userApiKey;
    }

    const response = await fetch(`${this.baseURL}/api/query/`, {
      method: 'POST',
      headers,
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Query failed');
    }

    return response.json();
  }
}

export const apiClient = new APIClient();
