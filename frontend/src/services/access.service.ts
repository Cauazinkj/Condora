import api from "@/lib/api";
import type { AccessLog } from "@/types";

export const accessService = {
  list: async (): Promise<AccessLog[]> => {
    const { data } = await api.get<AccessLog[]>("/logs");
    return data;
  },
};