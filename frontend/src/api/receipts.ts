import client from "../api/client";
import type {
  Receipt,
  ReceiptDetail,
  ReceiptUpdate,
  ReceiptUploadResponse,
} from "../types/receipt";

export async function fetchReceipts(params?: {
  page?: number;
  limit?: number;
  status?: string;
}): Promise<{ receipts: Receipt[]; total: number; page: number; pages: number }> {
  const { data } = await client.get("/receipts", { params });
  return data;
}

export async function fetchReceipt(id: number): Promise<ReceiptDetail> {
  const { data } = await client.get<ReceiptDetail>(`/receipts/${id}`);
  return data;
}

export async function uploadReceipt(
  file: File,
  onProgress?: (percent: number) => void
): Promise<ReceiptUploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await client.post<ReceiptUploadResponse>(
    "/receipts/upload",
    formData,
    {
      headers: { "Content-Type": "multipart/form-data" },
      onUploadProgress: (event) => {
        if (event.total && onProgress) {
          onProgress(Math.round((event.loaded * 100) / event.total));
        }
      },
    }
  );
  return data;
}

export async function updateReceipt(
  id: number,
  payload: ReceiptUpdate
): Promise<Receipt> {
  const { data } = await client.put<Receipt>(`/receipts/${id}`, payload);
  return data;
}

export async function deleteReceipt(id: number): Promise<void> {
  await client.delete(`/receipts/${id}`);
}

export async function reprocessReceipt(id: number): Promise<Receipt> {
  const { data } = await client.post<Receipt>(`/receipts/${id}/reprocess`);
  return data;
}

export function getReceiptImageUrl(imagePath: string): string {
  const base = client.defaults.baseURL || "/api";
  return `${base}/receipts/image/${imagePath}`;
}
