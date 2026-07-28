import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { HomePage } from "../src/pages/HomePage";
import { cafeApi } from "../src/services/api";
import type { Cafe } from "../src/types/cafe";

vi.mock("../src/features/map/CafeMap", () => ({
  CafeMap: () => <div data-testid="cafe-map">Bản đồ</div>,
  default: () => <div data-testid="cafe-map">Bản đồ</div>,
}));

vi.mock("../src/services/api", async () => {
  const actual =
    await vi.importActual<typeof import("../src/services/api")>(
      "../src/services/api",
    );
  return {
    ...actual,
    cafeApi: { list: vi.fn(), getBySlug: vi.fn() },
  };
});

const cafes: Cafe[] = [
  {
    id: "1",
    name: "Góc Nhỏ UIT",
    slug: "goc-nho-uit",
    description: "Yên tĩnh",
    address: "Linh Trung, Thủ Đức",
    ward: "Linh Trung",
    district: "Thủ Đức",
    city: "TP. Hồ Chí Minh",
    latitude: 10.87,
    longitude: 106.8,
    price_min: 25000,
    price_max: 49000,
    avg_rating: 4.7,
    cover_image_url: "/cafe-placeholder.svg",
    images: ["/cafe-placeholder.svg"],
    google_maps_url: "https://maps.google.com",
    status: "active",
    vibes: ["study", "affordable"],
    amenities: ["Wi-Fi", "Ổ cắm"],
    opening_hours: { "Mỗi ngày": "07:00 - 22:00" },
    social_links: {},
    last_verified_at: "2026-07-15T09:00:00+07:00",
  },
  {
    id: "2",
    name: "Rang Lab",
    slug: "rang-lab",
    description: "Cà phê ngon",
    address: "Hiệp Bình Chánh, Thủ Đức",
    ward: "Hiệp Bình Chánh",
    district: "Thủ Đức",
    city: "TP. Hồ Chí Minh",
    latitude: 10.83,
    longitude: 106.72,
    price_min: 45000,
    price_max: 89000,
    avg_rating: 4.8,
    cover_image_url: "/cafe-placeholder.svg",
    images: ["/cafe-placeholder.svg"],
    google_maps_url: "https://maps.google.com",
    status: "active",
    vibes: ["drink_quality"],
    amenities: ["Wi-Fi", "Quầy bar"],
    opening_hours: { "Mỗi ngày": "07:00 - 21:00" },
    social_links: {},
    last_verified_at: "2026-07-15T09:00:00+07:00",
  },
];

function renderPage() {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <HomePage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("HomePage", () => {
  beforeEach(() => {
    vi.mocked(cafeApi.list).mockResolvedValue({
      items: cafes,
      total: cafes.length,
      limit: 20,
      offset: 0,
    });
  });

  it("renders the home page", async () => {
    renderPage();
    expect(
      screen.getByRole("heading", {
        name: /Hôm nay bạn muốn tìm quán có gu gì/i,
      }),
    ).toBeInTheDocument();
    expect(await screen.findByTestId("cafe-map")).toBeInTheDocument();
  });

  it("shows loading state", () => {
    vi.mocked(cafeApi.list).mockReturnValue(new Promise(() => undefined));
    renderPage();
    expect(screen.getByText("Đang tìm quán hợp gu...")).toBeInTheDocument();
  });

  it("shows cafe list", async () => {
    renderPage();
    expect(await screen.findByText("Góc Nhỏ UIT")).toBeInTheDocument();
    expect(screen.getByText("Rang Lab")).toBeInTheDocument();
  });

  it("filters by vibe", async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByText("Góc Nhỏ UIT");
    await user.click(screen.getByRole("button", { name: "Học bài" }));
    expect(screen.getByText("Góc Nhỏ UIT")).toBeInTheDocument();
    expect(screen.queryByText("Rang Lab")).not.toBeInTheDocument();
  });

  it("uses OR semantics for multiple vibes", async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByText("Góc Nhỏ UIT");
    await user.click(screen.getByRole("button", { name: "Học bài" }));
    await user.click(screen.getByRole("button", { name: "Nước ngon" }));
    expect(screen.getByText("Góc Nhỏ UIT")).toBeInTheDocument();
    expect(screen.getByText("Rang Lab")).toBeInTheDocument();
  });

  it("shows empty state", async () => {
    const user = userEvent.setup();
    renderPage();
    await screen.findByText("Góc Nhỏ UIT");
    await user.type(
      screen.getByPlaceholderText("Tìm tên quán hoặc địa chỉ..."),
      "không tồn tại",
    );
    expect(
      screen.getByText("Chưa tìm thấy quán phù hợp"),
    ).toBeInTheDocument();
  });
});
