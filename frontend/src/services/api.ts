import type { Cafe, CafeListResponse } from "../types/cafe";

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "/api/v1").replace(
  /\/+$/,
  "",
);
const TIMEOUT_MS = 12_000;

export class ApiError extends Error {
  constructor(message: string, readonly status?: number) {
    super(message);
  }
}

export async function request<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: { Accept: "application/json", ...init.headers },
      signal: controller.signal,
    });
    if (!response.ok) {
      const body = (await response.json().catch(() => null)) as {
        error?: { message?: string };
      } | null;
      const detail =
        body?.error?.message ??
        (body as { detail?: string } | null)?.detail ??
        "Không thể tải dữ liệu. Vui lòng thử lại.";
      throw new ApiError(detail, response.status);
    }
    if (response.status === 204) return undefined as T;
    return (await response.json()) as T;
  } catch (error) {
    if (error instanceof ApiError) throw error;
    if (error instanceof DOMException && error.name === "AbortError") {
      throw new ApiError("Máy chủ phản hồi quá lâu. Vui lòng thử lại.");
    }
    throw new ApiError("Không thể kết nối máy chủ. Vui lòng kiểm tra lại.");
  } finally {
    window.clearTimeout(timeout);
  }
}

export const cafeApi = {
  list: () => request<CafeListResponse>("/cafes"),
  getBySlug: (slug: string) => request<Cafe>(`/cafes/${encodeURIComponent(slug)}`),
};
