import { afterEach, describe, expect, it, vi } from "vitest";
import { adminApi, adminSession } from "../src/services/adminApi";

describe("adminApi", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    sessionStorage.clear();
  });

  it("adds bearer auth and clears it on 401", async () => {
    adminSession.setToken("secret-test-token");
    const unauthorized = vi.fn();
    window.addEventListener("gucafe:unauthorized", unauthorized);
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ detail: "Expired" }), {
        status: 401,
        headers: { "Content-Type": "application/json" },
      }),
    );
    vi.stubGlobal("fetch", fetchMock);

    await expect(adminApi.me()).rejects.toThrow("Expired");
    expect(fetchMock.mock.calls[0][1].headers.Authorization).toBe(
      "Bearer secret-test-token",
    );
    expect(adminSession.getToken()).toBeNull();
    expect(unauthorized).toHaveBeenCalled();
    window.removeEventListener("gucafe:unauthorized", unauthorized);
  });
});
