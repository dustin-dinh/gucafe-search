import { afterEach, describe, expect, it, vi } from "vitest";

describe("cafeApi", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
    vi.resetModules();
  });

  it("removes trailing slashes from VITE_API_BASE_URL", async () => {
    vi.stubEnv("VITE_API_BASE_URL", "https://api.example.com/api/v1/");
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: () =>
        Promise.resolve({ items: [], total: 0, limit: 20, offset: 0 }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const { cafeApi } = await import("../src/services/api");
    await cafeApi.list();

    expect(fetchMock).toHaveBeenCalledWith(
      "https://api.example.com/api/v1/cafes",
      expect.any(Object),
    );
  });
});
