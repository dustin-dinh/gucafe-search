import { ApiError, request } from "./api";
import type {
  AdminCafe,
  AdminCafeList,
  AdminCafeWrite,
  AdminLoginResponse,
  AdminUser,
  Amenity,
  VibeTag,
} from "../types/admin";

const TOKEN_KEY = "gucafe.admin.token";

export const adminSession = {
  getToken: () => sessionStorage.getItem(TOKEN_KEY),
  setToken: (token: string) => sessionStorage.setItem(TOKEN_KEY, token),
  clear: () => sessionStorage.removeItem(TOKEN_KEY),
};

async function adminRequest<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const token = adminSession.getToken();
  try {
    return await request<T>(path, {
      ...init,
      headers: {
        ...(init.body ? { "Content-Type": "application/json" } : {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...init.headers,
      },
    });
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) {
      adminSession.clear();
      window.dispatchEvent(new Event("gucafe:unauthorized"));
    }
    throw error;
  }
}

export const adminApi = {
  login: (email: string, password: string) =>
    request<AdminLoginResponse>("/auth/admin/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    }),
  me: () => adminRequest<AdminUser>("/auth/admin/me"),
  logout: () => adminRequest<void>("/auth/admin/logout", { method: "POST" }),
  listCafes: (query = "", status = "") => {
    const params = new URLSearchParams();
    if (query) params.set("q", query);
    if (status) params.set("status", status);
    return adminRequest<AdminCafeList>(`/admin/cafes?${params}`);
  },
  getCafe: (id: string) => adminRequest<AdminCafe>(`/admin/cafes/${id}`),
  createCafe: (data: AdminCafeWrite) =>
    adminRequest<AdminCafe>("/admin/cafes", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  updateCafe: (id: string, data: AdminCafeWrite) =>
    adminRequest<AdminCafe>(`/admin/cafes/${id}`, {
      method: "PUT",
      body: JSON.stringify(data),
    }),
  hideCafe: (id: string) =>
    adminRequest<AdminCafe>(`/admin/cafes/${id}`, { method: "DELETE" }),
  createImage: (id: string, image_url: string) =>
    adminRequest(`/admin/cafes/${id}/images`, {
      method: "POST",
      body: JSON.stringify({ image_url, source_type: "external" }),
    }),
  createSocialLink: (id: string, platform: string, url: string) =>
    adminRequest(`/admin/cafes/${id}/social-links`, {
      method: "POST",
      body: JSON.stringify({ platform, url, is_official: true }),
    }),
  replaceOpeningHours: (
    id: string,
    items: Array<{
      day_of_week: number;
      open_time: string | null;
      close_time: string | null;
      is_closed: boolean;
    }>,
  ) =>
    adminRequest(`/admin/cafes/${id}/opening-hours`, {
      method: "PUT",
      body: JSON.stringify(items),
    }),
  listAmenities: () => adminRequest<Amenity[]>("/admin/amenities"),
  replaceAmenities: (
    id: string,
    items: Array<{ amenity_id: string; available: boolean; notes: string | null }>,
  ) =>
    adminRequest(`/admin/cafes/${id}/amenities`, {
      method: "PUT",
      body: JSON.stringify({ items }),
    }),
  listVibes: () => adminRequest<VibeTag[]>("/admin/vibes"),
  replaceVibes: (
    id: string,
    items: Array<{ vibe_tag_id: string; score: number; source: "admin" }>,
  ) =>
    adminRequest(`/admin/cafes/${id}/vibes`, {
      method: "PUT",
      body: JSON.stringify({ items }),
    }),
};
