import { apiClient } from './client';

export interface InventoryMatch {
  sku: string;
  brand: string;
  model: string;
  page: string;
  series?: string;
  type: {
    kind: string;
    material: string;
    look?: string;
    texture?: string;
    finish?: string;
    edge?: string;
  };
  formats: { shape: string; size: [number, number]; depth?: number }[];
  length?: number;
  width?: number;
  thickness?: number;
  vendors: {
    sku: string;
    store: string;
    name: string;
    page: string;
    price?: number;
    discontinued?: number;
  }[];
}

export function addInventoryMatch(reportId: string, match: InventoryMatch) {
  return apiClient.post<{ id: string }>(
    `/report/${encodeURIComponent(reportId)}/inventory`,
    match
  );
}
