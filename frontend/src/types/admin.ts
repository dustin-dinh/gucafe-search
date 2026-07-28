export type CafeStatus = "draft" | "active" | "hidden" | "closed";

export interface AdminUser {
  id: string;
  full_name: string;
  email: string;
  role: string;
  is_active: boolean;
}

export interface AdminLoginResponse {
  access_token: string;
  token_type: "bearer";
  expires_in: number;
  user: AdminUser;
}

export interface AdminCafe {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  address: string;
  ward: string | null;
  district: string | null;
  city: string;
  latitude: number;
  longitude: number;
  price_min: number | null;
  price_max: number | null;
  avg_rating: number;
  cover_image_url: string | null;
  google_maps_url: string | null;
  status: CafeStatus;
  last_verified_at: string | null;
  created_at: string;
  updated_at: string;
}

export type AdminCafeWrite = Omit<
  AdminCafe,
  "id" | "created_at" | "updated_at"
>;

export interface AdminCafeList {
  items: AdminCafe[];
  total: number;
  limit: number;
  offset: number;
}

export interface Amenity {
  id: string;
  name: string;
  icon: string | null;
  description: string | null;
}

export interface VibeTag {
  id: string;
  code: string;
  name: string;
  description: string | null;
}
