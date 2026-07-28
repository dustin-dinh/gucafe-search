import { createBrowserRouter } from "react-router";
import { CafeDetailPage } from "../pages/CafeDetailPage";
import { HomePage } from "../pages/HomePage";
import { NotFoundPage } from "../pages/NotFoundPage";

export const router = createBrowserRouter([
  { path: "/", element: <HomePage /> },
  { path: "/cafes/:slug", element: <CafeDetailPage /> },
  {
    path: "/admin/login",
    lazy: async () => ({
      Component: (await import("../admin/AdminLoginPage")).AdminLoginPage,
    }),
  },
  {
    path: "/admin",
    lazy: async () => ({
      Component: (await import("../admin/AdminLayout")).AdminLayout,
    }),
    children: [
      {
        index: true,
        lazy: async () => ({
          Component: (await import("../admin/AdminCafeListPage"))
            .AdminCafeListPage,
        }),
      },
      {
        path: "cafes",
        lazy: async () => ({
          Component: (await import("../admin/AdminCafeListPage"))
            .AdminCafeListPage,
        }),
      },
      {
        path: "cafes/new",
        lazy: async () => ({
          Component: (await import("../admin/AdminCafeFormPage"))
            .AdminCafeFormPage,
        }),
      },
      {
        path: "cafes/:id/edit",
        lazy: async () => ({
          Component: (await import("../admin/AdminCafeFormPage"))
            .AdminCafeFormPage,
        }),
      },
      {
        path: "cafes/:id",
        lazy: async () => ({
          Component: (await import("../admin/AdminCafeDetailPage"))
            .AdminCafeDetailPage,
        }),
      },
    ],
  },
  { path: "*", element: <NotFoundPage /> },
]);
