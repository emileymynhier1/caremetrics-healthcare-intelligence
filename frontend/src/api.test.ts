import { afterEach, expect, it, vi } from "vitest";
import { ApiError, createApiClient } from "./api";
afterEach(() => vi.unstubAllGlobals());
it("preserves structured validation errors and non-JSON server failures", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({ detail: [{ msg: "Invalid due date" }] }),
          { status: 422 },
        ),
      )
      .mockResolvedValueOnce(
        new Response("Unavailable", {
          status: 503,
          statusText: "Service unavailable",
        }),
      ),
  );
  await expect(createApiClient("analyst").json("/initiatives")).rejects.toThrow(
    "Invalid due date",
  );
  await expect(
    createApiClient("analyst").json("/overview"),
  ).rejects.toMatchObject({
    status: 503,
    message: "Service unavailable",
  } satisfies Partial<ApiError>);
});
it("cancels superseded reads through the transport", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn(
      (_url: string, options: RequestInit) =>
        new Promise((_resolve, reject) =>
          options.signal?.addEventListener("abort", () =>
            reject(new DOMException("Aborted", "AbortError")),
          ),
        ),
    ),
  );
  const controller = new AbortController();
  const pending = createApiClient("analyst", controller.signal).json(
    "/quality",
  );
  controller.abort();
  await expect(pending).rejects.toMatchObject({ name: "AbortError" });
});
it("keeps downloads within the local API path boundary", async () => {
  const fetchMock = vi.fn();
  vi.stubGlobal("fetch", fetchMock);
  await expect(
    createApiClient("executive").download(
      "//outside.example/file",
      "report.pdf",
    ),
  ).rejects.toThrow("Invalid API path");
  expect(fetchMock).not.toHaveBeenCalled();
});
