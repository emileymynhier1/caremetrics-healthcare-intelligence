/** Local-only API transport. Public builds never import this module. */
export type FhirResult = {
  valid: boolean;
  errors: string[];
  mapped: {
    synthetic_id: string;
    resource_type: string;
    mapped_entity: string;
  }[];
  limitation: string;
};

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

export function createApiClient(role: string, signal?: AbortSignal) {
  async function response(path: string, options: RequestInit = {}) {
    if (!path.startsWith("/") || path.startsWith("//"))
      throw new Error("Invalid API path");
    const headers = new Headers(options.headers);
    headers.set("X-Demo-Role", role);
    if (options.body) headers.set("Content-Type", "application/json");
    const result = await fetch("/api" + path, {
      ...options,
      signal: options.signal ?? signal,
      headers,
    });
    if (!result.ok) {
      const body: unknown = await result.json().catch(() => null);
      const detail =
        body && typeof body === "object" && "detail" in body
          ? body.detail
          : result.statusText;
      throw new ApiError(
        result.status,
        typeof detail === "string" ? detail : JSON.stringify(detail),
      );
    }
    return result;
  }
  return {
    // Response types are explicit at the call sites; untyped responses remain unknown.
    async json<T = unknown>(
      path: string,
      options: RequestInit = {},
    ): Promise<T> {
      return (await response(path, options)).json() as Promise<T>;
    },
    async download(path: string, filename: string) {
      const blob = await (await response(path)).blob();
      const url = URL.createObjectURL(blob);
      try {
        const anchor = document.createElement("a");
        anchor.href = url;
        anchor.download = filename;
        anchor.click();
      } finally {
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      }
    },
  };
}
