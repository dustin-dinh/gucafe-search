import { QueryClient } from "@tanstack/react-query";
import { ApiError } from "../services/api";

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000,
      retry: (failureCount, error) =>
        failureCount < 2 &&
        (!(error instanceof ApiError) || !error.status || error.status >= 500),
      retryDelay: (attempt) => Math.min(1000 * 2 ** attempt, 4000),
    },
  },
});
