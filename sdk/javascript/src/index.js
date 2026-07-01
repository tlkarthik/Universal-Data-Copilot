/**
 * Universal Data Copilot JavaScript SDK
 *
 * Simple client for querying procurement data using natural language.
 *
 * @example
 * const DataCopilot = require('@universal/data-copilot');
 * const copilot = new DataCopilot();
 *
 * const result = await copilot.query("Show top 10 suppliers");
 * console.log(result.sql, result.results);
 */

class DataCopilot {
  /**
   * Initialize Data Copilot client
   * @param {string} baseURL - Base URL of the API (default: http://localhost:8000)
   * @param {string} apiKey - Optional API key for authentication
   */
  constructor(baseURL = 'http://localhost:8000', apiKey = null) {
    this.baseURL = baseURL.replace(/\/$/, '');
    this.apiKey = apiKey;
  }

  /**
   * Execute a natural language query
   * @param {string} question - Natural language question
   * @returns {Promise<Object>} Query result with sql, results, row_count, etc.
   */
  async query(question) {
    const response = await fetch(`${this.baseURL}/api/query/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(this.apiKey && { 'Authorization': `Bearer ${this.apiKey}` })
      },
      body: JSON.stringify({ question })
    });

    if (!response.ok) {
      throw new Error(`Query failed: ${response.statusText}`);
    }

    return await response.json();
  }

  /**
   * Get just the results from a query
   * @param {string} question - Natural language question
   * @returns {Promise<Array>} Array of result objects
   */
  async getResults(question) {
    const result = await this.query(question);
    return result.results || [];
  }

  /**
   * Get the generated SQL for a question
   * @param {string} question - Natural language question
   * @returns {Promise<string>} Generated SQL string
   */
  async getSQL(question) {
    const result = await this.query(question);
    return result.sql || '';
  }

  /**
   * Check API health
   * @returns {Promise<Object>} Health status
   */
  async health() {
    const response = await fetch(`${this.baseURL}/api/query/health`);
    if (!response.ok) {
      throw new Error(`Health check failed: ${response.statusText}`);
    }
    return await response.json();
  }
}

// Export for Node.js and browsers
if (typeof module !== 'undefined' && module.exports) {
  module.exports = DataCopilot;
}

// Example usage
/*
const copilot = new DataCopilot();

// Test health
copilot.health().then(status => console.log('Health:', status));

// Run a query
copilot.query("Show top 10 suppliers by region").then(result => {
  console.log(`Found ${result.row_count} rows`);
  console.log(`SQL: ${result.sql}`);
  console.log(`Results:`, result.results.slice(0, 3));
});
*/
