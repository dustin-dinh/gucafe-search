import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AdminCafeDetailPage } from "../src/admin/AdminCafeDetailPage";
import { AdminCafeFormPage } from "../src/admin/AdminCafeFormPage";
import { AdminCafeListPage } from "../src/admin/AdminCafeListPage";
import { AdminLayout } from "../src/admin/AdminLayout";
import { AdminLoginPage } from "../src/admin/AdminLoginPage";
import { ApiError } from "../src/services/api";
import { adminApi, adminSession } from "../src/services/adminApi";
import type { AdminCafe } from "../src/types/admin";

vi.mock("../src/services/adminApi", () => {
  let token: string | null = null;
  return {
    adminSession: {
      getToken: vi.fn(() => token),
      setToken: vi.fn((value: string) => {
        token = value;
      }),
      clear: vi.fn(() => {
        token = null;
      }),
    },
    adminApi: {
      login: vi.fn(),
      logout: vi.fn(),
      listCafes: vi.fn(),
      getCafe: vi.fn(),
      createCafe: vi.fn(),
      updateCafe: vi.fn(),
      hideCafe: vi.fn(),
      createImage: vi.fn(),
      createSocialLink: vi.fn(),
      replaceOpeningHours: vi.fn(),
      listAmenities: vi.fn(),
      replaceAmenities: vi.fn(),
      listVibes: vi.fn(),
      replaceVibes: vi.fn(),
    },
  };
});

const cafe: AdminCafe = {
  id: "cafe-1",
  name: "Gu Cafe",
  slug: "gu-cafe",
  description: "Yên tĩnh",
  address: "1 Võ Văn Ngân",
  ward: "Linh Chiểu",
  district: "Thủ Đức",
  city: "TP. Hồ Chí Minh",
  latitude: 10.85,
  longitude: 106.77,
  price_min: 25000,
  price_max: 60000,
  avg_rating: 4.5,
  cover_image_url: "https://example.com/cafe.jpg",
  google_maps_url: "https://maps.google.com",
  status: "active",
  last_verified_at: "2026-07-28T08:00:00Z",
  created_at: "2026-07-28T08:00:00Z",
  updated_at: "2026-07-28T08:00:00Z",
};

function renderWithQuery(children: React.ReactNode) {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>{children}</QueryClientProvider>,
  );
}

describe("admin pages", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    adminSession.clear();
    vi.mocked(adminApi.listCafes).mockResolvedValue({
      items: [cafe],
      total: 1,
      limit: 20,
      offset: 0,
    });
    vi.mocked(adminApi.getCafe).mockResolvedValue(cafe);
    vi.mocked(adminApi.listAmenities).mockResolvedValue([]);
    vi.mocked(adminApi.listVibes).mockResolvedValue([]);
  });

  it("logs in and redirects", async () => {
    vi.mocked(adminApi.login).mockResolvedValue({
      access_token: "token",
      token_type: "bearer",
      expires_in: 3600,
      user: {
        id: "admin-1",
        full_name: "Admin",
        email: "admin@example.com",
        role: "admin",
        is_active: true,
      },
    });
    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={["/admin/login"]}>
        <Routes>
          <Route path="/admin/login" element={<AdminLoginPage />} />
          <Route path="/admin/cafes" element={<p>Danh sách đã mở</p>} />
        </Routes>
      </MemoryRouter>,
    );
    await user.type(screen.getByLabelText("Email"), "admin@example.com");
    await user.type(screen.getByLabelText("Mật khẩu"), "correct-password");
    await user.click(screen.getByRole("button", { name: "Đăng nhập" }));
    expect(await screen.findByText("Danh sách đã mở")).toBeInTheDocument();
    expect(adminSession.setToken).toHaveBeenCalledWith("token");
  });

  it("shows login errors", async () => {
    vi.mocked(adminApi.login).mockRejectedValue(
      new ApiError("Email hoặc mật khẩu không đúng.", 401),
    );
    const user = userEvent.setup();
    render(
      <MemoryRouter>
        <AdminLoginPage />
      </MemoryRouter>,
    );
    await user.type(screen.getByLabelText("Email"), "admin@example.com");
    await user.type(screen.getByLabelText("Mật khẩu"), "wrong");
    await user.click(screen.getByRole("button", { name: "Đăng nhập" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Email hoặc mật khẩu không đúng.",
    );
  });

  it("redirects protected routes without a token", () => {
    render(
      <MemoryRouter initialEntries={["/admin/cafes"]}>
        <Routes>
          <Route path="/admin/login" element={<p>Trang đăng nhập</p>} />
          <Route path="/admin" element={<AdminLayout />}>
            <Route path="cafes" element={<p>Nội dung bảo vệ</p>} />
          </Route>
        </Routes>
      </MemoryRouter>,
    );
    expect(screen.getByText("Trang đăng nhập")).toBeInTheDocument();
    expect(screen.queryByText("Nội dung bảo vệ")).not.toBeInTheDocument();
  });

  it("renders the cafe list", async () => {
    renderWithQuery(
      <MemoryRouter>
        <AdminCafeListPage />
      </MemoryRouter>,
    );
    expect(await screen.findByText("Gu Cafe")).toBeInTheDocument();
    expect(screen.getByText("Tổng cộng: 1")).toBeInTheDocument();
  });

  it("keeps create form data on a server validation error", async () => {
    vi.mocked(adminApi.createCafe).mockRejectedValue(
      new ApiError("Slug already exists", 409),
    );
    const user = userEvent.setup();
    renderWithQuery(
      <MemoryRouter>
        <AdminCafeFormPage />
      </MemoryRouter>,
    );
    await user.type(screen.getByLabelText("Tên"), "Gu Cafe");
    await user.type(screen.getByLabelText("Slug"), "gu-cafe");
    await user.type(screen.getByLabelText("Địa chỉ"), "1 Võ Văn Ngân");
    await user.click(screen.getByRole("button", { name: "Lưu quán" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Slug already exists",
    );
    expect(screen.getByLabelText("Tên")).toHaveValue("Gu Cafe");
  });

  it("loads and edits a cafe", async () => {
    vi.mocked(adminApi.updateCafe).mockResolvedValue({
      ...cafe,
      name: "Gu Cafe Updated",
    });
    const user = userEvent.setup();
    renderWithQuery(
      <MemoryRouter initialEntries={["/admin/cafes/cafe-1/edit"]}>
        <Routes>
          <Route
            path="/admin/cafes/:id/edit"
            element={<AdminCafeFormPage />}
          />
          <Route
            path="/admin/cafes/:id"
            element={<p>Đã lưu chỉnh sửa</p>}
          />
        </Routes>
      </MemoryRouter>,
    );
    expect(await screen.findByDisplayValue("Gu Cafe")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Lưu quán" }));
    expect(await screen.findByText("Đã lưu chỉnh sửa")).toBeInTheDocument();
    expect(adminApi.updateCafe).toHaveBeenCalled();
  });

  it("submits opening hours and exact vibe scores", async () => {
    vi.mocked(adminApi.listVibes).mockResolvedValue([
      { id: "vibe-1", code: "study", name: "Học bài", description: null },
    ]);
    vi.mocked(adminApi.replaceOpeningHours).mockResolvedValue({});
    vi.mocked(adminApi.replaceVibes).mockResolvedValue({});
    const user = userEvent.setup();
    renderWithQuery(
      <MemoryRouter initialEntries={["/admin/cafes/cafe-1"]}>
        <Routes>
          <Route
            path="/admin/cafes/:id"
            element={<AdminCafeDetailPage />}
          />
        </Routes>
      </MemoryRouter>,
    );
    expect(await screen.findByText("Gu Cafe")).toBeInTheDocument();
    const hoursSection = screen
      .getByRole("heading", { name: "Giờ mở cửa" })
      .closest("section")!;
    await user.click(within(hoursSection).getByRole("button", { name: "Lưu" }));
    await waitFor(() =>
      expect(adminApi.replaceOpeningHours).toHaveBeenCalled(),
    );

    const vibeSection = screen
      .getByRole("heading", { name: "Điểm gu" })
      .closest("section")!;
    const slider = within(vibeSection).getByLabelText("Điểm Học bài");
    fireEvent.change(slider, { target: { value: "0.9" } });
    await user.click(within(vibeSection).getByRole("button", { name: "Lưu" }));
    await waitFor(() =>
      expect(adminApi.replaceVibes).toHaveBeenCalledWith("cafe-1", [
        { vibe_tag_id: "vibe-1", score: 0.9, source: "admin" },
      ]),
    );
  });
});
